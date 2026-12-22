"""External workspace lock ownership, cancellation and process observation."""

from __future__ import annotations

import fcntl
import os
import signal
import stat
import subprocess
import time
from contextlib import contextmanager
from pathlib import Path
from typing import Any, Iterator, Literal, Mapping

from analysis.stage_io import StageError, atomic_bytes, confined, encode, read_json

_OBSERVATION_TIMEOUT_SECONDS = 2.0
RSS_SAMPLE_INTERVAL_SECONDS = 0.05
# Linux reports zero RSS while it is still freeing an exiting worker's memory.
# That can outlast one sampling interval for a worker using several hundred MiB.
_EXIT_CONFIRMATION_SECONDS = 2.0


@contextmanager
def workspace_lock(workspace: Path) -> Iterator[int]:
    """Serialize this external workspace only; never acquire a collection lease."""
    path = confined(workspace, "writer.lock")
    fd = os.open(path, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        metadata = os.fstat(fd)
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1:
            raise StageError("workspace lock must be a private regular file")
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise StageError("workspace already has an active writer") from exc
        yield fd
    finally:
        os.close(fd)


def request_cancel(workspace: Path) -> Path:
    """Request cooperative cancellation of one named attempt, without signalling others."""
    active = read_json(confined(workspace, "active.json"))
    token = active.get("attempt")
    if active.get("status") != "running" or not isinstance(token, str):
        raise StageError("no running attempt is recorded")
    if len(token) != 32 or any(c not in "0123456789abcdef" for c in token):
        raise StageError("invalid attempt token")
    target = confined(workspace, f"cancel-{token}.json")
    atomic_bytes(target, encode({"attempt": token}))
    return target


def _stop_owned(process: subprocess.Popen[bytes]) -> None:
    """Reap the actual child; escalate only within its newly owned process group."""
    if process.poll() is not None:
        return
    try:
        os.killpg(process.pid, signal.SIGTERM)
    except ProcessLookupError:
        process.wait()
        return
    try:
        process.wait(timeout=2)
    except subprocess.TimeoutExpired:
        if process.poll() is None:
            try:
                os.killpg(process.pid, signal.SIGKILL)
            except ProcessLookupError:
                pass  # The owned group exited between the poll and signal.
        process.wait()


def _process_field(pid: int, field: Literal["lstart", "rss"], timeout_seconds: float) -> str | None:
    """Distinguish an absent process from a failed or empty observation."""
    result = subprocess.run(
        ["ps", "-p", str(pid), "-o", f"{field}="],
        capture_output=True,
        text=True,
        timeout=timeout_seconds,
        check=False,
    )
    if result.returncode == 1 and not result.stdout.strip() and not result.stderr.strip():
        return None
    if result.returncode != 0 or not result.stdout.strip():
        raise StageError(f"cannot observe worker {field} (ps exited {result.returncode})")
    return result.stdout.strip()


def _process_start(pid: int) -> str | None:
    """Read a narrow OS identity. Observation errors cannot mean an absent worker."""
    try:
        return _process_field(pid, "lstart", _OBSERVATION_TIMEOUT_SECONDS)
    except subprocess.TimeoutExpired as exc:
        raise StageError("worker lstart observation timed out") from exc


def _confirm_worker_exit(process: subprocess.Popen[bytes], deadline: float) -> int:
    """A disappearing process can lose its RSS just before the OS exposes its exit."""
    remaining = max(0.0, deadline - time.monotonic())
    try:
        return process.wait(timeout=min(_EXIT_CONFIRMATION_SECONDS, remaining))
    except subprocess.TimeoutExpired as exc:
        raise StageError("missing observation for live worker") from exc


def _observe_worker(
    process: subprocess.Popen[bytes],
    info: dict[str, Any],
    field: Literal["lstart", "rss"],
    *,
    timeout_seconds: float = _OBSERVATION_TIMEOUT_SECONDS,
) -> None:
    """Observe an owned worker and record failures before the supervisor stops it."""
    started = time.monotonic()
    try:
        value = _process_field(process.pid, field, timeout_seconds)
        if value is None or (field == "rss" and value == "0"):
            # A child can exit between the supervisor's poll and the ps query.
            code = _confirm_worker_exit(process, info["deadline_monotonic"])
            if code == 0 and not info.get("rss_samples"):
                raise StageError(f"worker exited before a valid {field} observation")
            info["exit_observed_during"] = field
            return
        if field == "lstart":
            info["process_start"] = value
            return
        if not value.isascii() or not value.isdecimal() or int(value) <= 0:
            raise StageError("invalid worker RSS")
        rss_kb = int(value)
        info["rss_samples"] = info.get("rss_samples", 0) + 1
        info["last_sampled_rss_kb"] = rss_kb
        info["peak_sampled_rss_kb"] = max(rss_kb, info.get("peak_sampled_rss_kb", 0))
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        info["observation_failure"] = {
            "field": field,
            "type": type(exc).__name__,
            "timeout_seconds": timeout_seconds,
            "deadline_monotonic": started + timeout_seconds,
            "elapsed_seconds": time.monotonic() - started,
            "child_returncode": process.poll(),
        }
        raise StageError(f"worker {field} observation failed: {exc}") from exc


def _require_worker_observations(info: Mapping[str, Any]) -> None:
    """Require an identified worker and consistent, in-budget samples before reuse."""
    pid = info.get("pid")
    count, limit = info.get("rss_samples"), info.get("max_rss_mb")
    last, peak = info.get("last_sampled_rss_kb"), info.get("peak_sampled_rss_kb")
    if (
        "observation_failure" in info
        or "failure_type" in info
        or ("exit_observed_during" in info and info["exit_observed_during"] != "rss")
        or type(pid) is not int
        or pid <= 0
        or not isinstance(info.get("process_start"), str)
        or not info["process_start"].strip()
        or type(count) is not int
        or count < 1
        or type(limit) is not int
        or type(last) is not int
        or type(peak) is not int
        or not 0 < last <= peak <= limit * 1024
        or (count == 1 and last != peak)
    ):
        raise StageError("incomplete or invalid worker observations")


def _refuse_live_previous_worker(workspace: Path) -> None:
    """A supervisor crash must not permit a second producer beside its orphan."""
    path = confined(workspace, "active.json")
    if not path.exists():
        return
    previous = read_json(path)
    if previous.get("status") != "running":
        return
    pid = previous.get("pid")
    if type(pid) is not int or pid <= 0:
        raise StageError("invalid previous worker identity")
    actual = _process_start(pid)
    if actual is not None and (previous.get("process_start") is None or actual == previous["process_start"]):
        raise StageError("previous worker is still live; refuse concurrent resume")


class StageCancelled(BaseException):
    """A Python producer observed its owned supervisor's termination request."""


class StageTimedOut(StageCancelled):
    """The worker's own budget expired, independently of its supervisor."""


def inherit_workspace_lock(workspace: Path, descriptor: int) -> None:
    """Keep the same kernel lock alive across supervisor death, before recording a PID."""
    expected = confined(workspace, "writer.lock").stat()
    actual = os.fstat(descriptor)
    if (
        not stat.S_ISREG(actual.st_mode)
        or actual.st_nlink != 1
        or (actual.st_dev, actual.st_ino) != (expected.st_dev, expected.st_ino)
    ):
        raise StageError("worker did not inherit its workspace lock")
    try:
        fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError as exc:
        raise StageError("worker workspace lock is held by another writer") from exc


def writer_held(workspace: Path) -> bool:
    """Observe the kernel lock without creating files or trusting an active record."""
    path = confined(workspace, "writer.lock")
    if not path.exists():
        return False
    descriptor = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        metadata = os.fstat(descriptor)
        if not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1:
            raise StageError("workspace lock must be a private regular file")
        try:
            fcntl.flock(descriptor, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return True
        return False
    finally:
        os.close(descriptor)
