"""Observe real worker startup without replacing imports or numerical operations."""

from __future__ import annotations

import subprocess
import sys
import time
from pathlib import Path
from typing import Any

import pytest

from analysis.stage_checkpoint import load_checkpoint
from analysis.stage_io import StageError, digest, encode, read_json
from analysis.stage_process import workspace_lock
from analysis.stage_workspace import admit_workspace
from tests.analysis.stage_fixtures import SCRIPT, run
from tests.analysis.stage_fixtures import prepared as prepared


def test_expired_worker_budget_refuses_before_numerical_imports(prepared: tuple[Path, Path]) -> None:
    _, workspace = prepared
    token = "a" * 32
    attempt = workspace / "attempts" / token
    attempt.mkdir(parents=True)
    (attempt / "started.json").write_bytes(
        encode(
            {
                "stage": "belief_sharing",
                "identity": admit_workspace(workspace)["identity"],
                "deadline_monotonic": time.monotonic() - 1,
            }
        )
    )
    marker = attempt / "unexpected-numerical-import"
    script = workspace / "source/scripts/analysis_stages.py"
    observer = """
import runpy, sys
from pathlib import Path
from typing import Any
marker, script, workspace, token, descriptor = sys.argv[1:]
def observe(event, args):
    if event == 'import' and args[0] == 'numpy':
        Path(marker).write_text('real numpy import began')
sys.addaudithook(observe)
sys.argv = [script, 'worker', '--workspace', workspace, '--stage', 'belief_sharing',
            '--attempt', token, '--lease-fd', descriptor]
runpy.run_path(script, run_name='__main__')
"""
    with workspace_lock(workspace) as descriptor:
        result = subprocess.run(
            [
                sys.executable,
                "-IB",
                "-c",
                observer,
                str(marker),
                str(script),
                str(workspace),
                token,
                str(descriptor),
            ],
            pass_fds=(descriptor,),
            capture_output=True,
            text=True,
            timeout=10,
        )
    assert not marker.exists(), "numerical imports preceded the worker's own budget admission"
    assert result.returncode == 124 and "budget expired" in result.stderr, result.stderr
    assert not (attempt / "producer-started.json").exists()


@pytest.mark.parametrize("field", ["lstart", "rss"])
def test_missing_observer_fails_closed_then_retries(prepared: tuple[Path, Path], field: str) -> None:
    """Remove access to ps in the test supervisor only, at the specified real lookup."""
    _, workspace = prepared
    stage = "belief_sharing"
    supervisor = """
import os, runpy, sys
field, script, workspace = sys.argv[1:]
def observe(event, args):
    if event == "subprocess.Popen" and args[0] == "ps" and args[1][-1] == field + "=":
        os.environ["PATH"] = os.path.join(workspace, "empty-search-path")
sys.addaudithook(observe)
sys.argv = [script, "run", "--workspace", workspace, "--stage", "belief_sharing", "--max-seconds", "60"]
runpy.run_path(script, run_name="__main__")
"""
    result = subprocess.run(
        [sys.executable, "-IB", "-c", supervisor, field, str(SCRIPT), str(workspace)],
        capture_output=True,
        text=True,
        timeout=90,
    )
    assert result.returncode == 2 and "Traceback" not in result.stderr
    failed = read_json(workspace / "active.json")
    retained = workspace / "attempts" / failed["attempt"] / "result.json"
    assert read_json(retained) == failed and failed["status"] == "failed"
    assert failed["observation_failure"]["field"] == field
    assert failed["observation_failure"]["type"] == "FileNotFoundError"
    assert failed["observation_failure"]["timeout_seconds"] == 2
    assert failed["observation_failure"]["deadline_monotonic"] > 0
    assert failed["observation_failure"]["elapsed_seconds"] >= 0
    assert type(failed["returncode"]) is int and failed["max_seconds"] == 60
    assert not (workspace / "completed" / stage).exists()
    retry = run(workspace)
    assert retry["status"] == "complete" and retry["attempt"] != failed["attempt"]
    assert retry["rss_samples"] > 0 and 0 < retry["last_sampled_rss_kb"] <= retry["peak_sampled_rss_kb"]
    assert read_json(retained) == failed
    load_checkpoint(workspace, stage, stage, retry["identity"])


def test_rehashed_receipt_cannot_hide_missing_observations(prepared: tuple[Path, Path]) -> None:
    _, workspace = prepared
    result = run(workspace)
    folder = workspace / "completed/belief_sharing"
    marker = read_json(folder / "complete.json")
    for change in (
        {"pid": 0},
        {"process_start": ""},
        {"rss_samples": 0},
        {"rss_samples": True},
        {"last_sampled_rss_kb": -1},
        {"peak_sampled_rss_kb": result["max_rss_mb"] * 1024 + 1},
        {"observation_failure": {}},
    ):
        data = encode({**result, **change})
        (folder / "result.json").write_bytes(data)
        (folder / "complete.json").write_bytes(encode({**marker, "result_sha256": digest(data)}))
        with pytest.raises(StageError, match="observation"):
            load_checkpoint(workspace, "belief_sharing", "belief_sharing", result["identity"])


def test_rehashed_observations_must_agree_with_the_real_attempt(prepared: tuple[Path, Path]) -> None:
    """Recomputing a checksum cannot change the original attempt or make an impossible sample valid."""
    _, workspace = prepared
    result = run(workspace)
    folder = workspace / "completed/belief_sharing"
    marker = read_json(folder / "complete.json")
    receipt = folder / "result.json"
    changes = {
        "single-sample": {"rss_samples": 1, "last_sampled_rss_kb": 1, "peak_sampled_rss_kb": 2},
        "failed": {"failure_type": "TimeoutExpired"},
        "exit-before-identity": {"exit_observed_during": "lstart"},
        "attempt": {"attempt": "other-attempt"},
        "wall-limit": {"max_seconds": result["max_seconds"] + 1},
        "memory-limit": {"max_rss_mb": result["max_rss_mb"] + 1},
        "file-limit": {"max_file_bytes": result["max_file_bytes"] + 1},
        "deadline": {"deadline_monotonic": result["deadline_monotonic"] + 1},
    }
    admitted = []
    for label, change in changes.items():
        data = encode({**result, **change})
        receipt.write_bytes(data)
        (folder / "complete.json").write_bytes(encode({**marker, "result_sha256": digest(data)}))
        try:
            load_checkpoint(workspace, "belief_sharing", "belief_sharing", result["identity"])
        except StageError as exc:
            assert "observation" in str(exc)
        else:
            admitted.append(label)
    assert not admitted
    receipt.write_bytes(encode(result))
    (folder / "complete.json").write_bytes(encode(marker))
    load_checkpoint(workspace, "belief_sharing", "belief_sharing", result["identity"])
    (folder / "started.json").unlink()
    with pytest.raises(StageError, match="started.json"):
        load_checkpoint(workspace, "belief_sharing", "belief_sharing", result["identity"])


def test_changed_worker_start_record_blocks_promotion(prepared: tuple[Path, Path]) -> None:
    """Exercise the real worker with an altered resource record before it starts."""
    _, workspace = prepared
    supervisor = """
import json, pathlib, runpy, sys
script, workspace = sys.argv[1:]
def change_budget(event, args):
    if event == "subprocess.Popen" and "worker" in args[1]:
        token = args[1][args[1].index("--attempt") + 1]
        path = pathlib.Path(workspace, "attempts", token, "started.json")
        record = json.loads(path.read_text())
        path.write_text(json.dumps({**record, "max_rss_mb": record["max_rss_mb"] + 1}))
sys.addaudithook(change_budget)
sys.argv = [script, "run", "--workspace", workspace, "--stage", "belief_sharing", "--max-seconds", "60"]
runpy.run_path(script, run_name="__main__")
"""
    result = subprocess.run(
        [sys.executable, "-IB", "-c", supervisor, str(SCRIPT), str(workspace)],
        capture_output=True,
        text=True,
        timeout=90,
    )
    assert result.returncode == 2 and "observations disagree" in result.stderr, result.stderr
    failed = read_json(workspace / "active.json")
    assert failed["status"] == "failed" and failed["returncode"] == 0
    assert read_json(workspace / "attempts" / failed["attempt"] / "result.json") == failed
    assert not (workspace / "completed/belief_sharing").exists()


def test_confirmed_teardown_does_not_add_an_rss_sample() -> None:
    """An actual absent PID after a valid sample can explain a missing final RSS."""
    from analysis.stage_process import _observe_worker, _require_worker_observations

    with subprocess.Popen(
        [sys.executable, "-ISc", "import sys; print('ready', flush=True); sys.stdin.read()"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as child:
        assert child.stdout and child.stdout.readline() == b"ready\n"
        info: dict[str, Any] = {
            "pid": child.pid,
            "deadline_monotonic": time.monotonic() + 10,
            "max_rss_mb": 1024,
        }
        _observe_worker(child, info, "lstart")
        _observe_worker(child, info, "rss")
        sample = info["last_sampled_rss_kb"]
        assert child.stdin
        child.stdin.close()
        assert child.wait(timeout=10) == 0
        _observe_worker(child, info, "rss")
        _require_worker_observations(info)
        assert info["exit_observed_during"] == "rss"
        assert info["rss_samples"] == 1
        assert info["peak_sampled_rss_kb"] == info["last_sampled_rss_kb"] == sample


def test_exit_confirmation_outlasts_one_sampling_interval() -> None:
    """A worker freeing a large address space exits after more than one interval."""
    from analysis.stage_process import RSS_SAMPLE_INTERVAL_SECONDS, _confirm_worker_exit

    delay = 8 * RSS_SAMPLE_INTERVAL_SECONDS
    with subprocess.Popen(
        [sys.executable, "-ISc", f"import time; print('ready', flush=True); time.sleep({delay})"],
        stdout=subprocess.PIPE,
    ) as child:
        assert child.stdout and child.stdout.readline() == b"ready\n"
        assert _confirm_worker_exit(child, time.monotonic() + 10) == 0


def test_real_rss_timeout_keeps_the_last_sample_and_child_state() -> None:
    """A zero probe allowance deterministically exercises the genuine ps timeout path."""
    from analysis.stage_process import _confirm_worker_exit, _observe_worker

    with subprocess.Popen(
        [sys.executable, "-ISc", "import sys; print('ready', flush=True); sys.stdin.read()"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as child:
        assert child.stdout and child.stdout.readline() == b"ready\n"
        info: dict[str, Any] = {"deadline_monotonic": time.monotonic() + 10}
        with pytest.raises(StageError, match="live worker"):
            _confirm_worker_exit(child, info["deadline_monotonic"])
        _observe_worker(child, info, "rss")
        last = info["last_sampled_rss_kb"]
        with pytest.raises(StageError, match="rss") as err:
            _observe_worker(child, info, "rss", timeout_seconds=0)
        assert isinstance(err.value.__cause__, subprocess.TimeoutExpired)
        failure = info["observation_failure"]
        assert failure["child_returncode"] is None and child.poll() is None
        assert failure["type"] == "TimeoutExpired" and failure["elapsed_seconds"] >= 0
        assert info["rss_samples"] == 1 and info["last_sampled_rss_kb"] == last > 0
        assert child.stdin
        child.stdin.close()
        assert child.wait(timeout=10) == 0
        assert _confirm_worker_exit(child, time.monotonic()) == 0


def test_clean_exit_during_missing_rss_query_cannot_authorize_completion(tmp_path: Path) -> None:
    """The child exits during the second ps launch, after a valid sample."""
    script = r"""
import os, subprocess, sys, time
sys.path.insert(0, sys.argv[1])
from analysis.stage_io import StageError
from analysis.stage_process import _observe_worker, _require_worker_observations
with subprocess.Popen([sys.executable, "-ISc", "import sys; print(1, flush=True); sys.stdin.read()"],
                      stdin=subprocess.PIPE, stdout=subprocess.PIPE) as child:
    assert child.stdout.readline() == b"1\n"
    info = {"max_rss_mb": 1024, "pid": child.pid, "deadline_monotonic": time.monotonic() + 10}
    _observe_worker(child, info, "lstart")
    _observe_worker(child, info, "rss")
    _require_worker_observations(info)
    def finish(event, args):
        if event == "subprocess.Popen" and args[0] == "ps":
            child.stdin.close()
            assert child.wait(timeout=10) == 0
            os.environ["PATH"] = sys.argv[2]
    sys.addaudithook(finish)
    try:
        _observe_worker(child, info, "rss")
    except StageError:
        assert info["observation_failure"]["child_returncode"] == 0
        assert info["rss_samples"] == 1
    else:
        raise AssertionError("lost observation went unreported")
    try:
        _require_worker_observations(info)
    except StageError:
        pass
    else:
        raise AssertionError("observation failure was ignored")
"""
    subprocess.run(
        [sys.executable, "-IB", "-c", script, str(SCRIPT.parents[1] / "src"), str(tmp_path)],
        check=True,
        timeout=30,
    )


def test_ps_probe_timeout_is_not_a_scientific_worker_failure() -> None:
    """Classify a probe TimeoutExpired without a macOS ps or a live supervisor."""
    from analysis.stage_process import StageCancelled
    from analysis.stage_runner import _record_supervisor_exception

    probe = subprocess.TimeoutExpired(["ps", "-p", "1", "-o", "rss="], 2)
    wrapped = StageError("worker rss observation failed")
    wrapped.__cause__ = probe
    inner = StageError("missing observation for live worker")
    inner.__cause__ = subprocess.TimeoutExpired(cmd="ps", timeout=2)
    nested = StageError("worker rss observation failed")
    nested.__cause__ = inner
    missing = StageError("worker rss observation failed")
    missing.__cause__ = FileNotFoundError("ps")

    assert _record_supervisor_exception("failed", probe) == ("observation_timeout", "TimeoutExpired")
    assert _record_supervisor_exception("failed", wrapped) == ("observation_timeout", "TimeoutExpired")
    assert _record_supervisor_exception("failed", nested) == ("observation_timeout", "TimeoutExpired")
    assert _record_supervisor_exception("failed", missing) == ("failed", "StageError")
    assert _record_supervisor_exception("failed", StageError("worker completion mismatch")) == (
        "failed",
        "StageError",
    )
    assert _record_supervisor_exception("timed_out", StageError("worker completion mismatch")) == (
        "timed_out",
        "StageError",
    )
    assert _record_supervisor_exception("memory_budget", OSError("disk")) == ("memory_budget", "OSError")
    assert _record_supervisor_exception("failed", StageCancelled("stage supervisor received signal 15")) == (
        "cancelled",
        "StageCancelled",
    )
    cancelled = _record_supervisor_exception("timed_out", KeyboardInterrupt())
    assert cancelled == ("cancelled", "KeyboardInterrupt")
    assert _record_supervisor_exception("failed", probe)[0] not in {"complete", "failed", "timed_out"}
    # The classified timeout is still incomplete evidence and cannot be reused.
    from analysis.stage_process import _require_worker_observations

    reason, failure_type = _record_supervisor_exception("failed", wrapped)
    with pytest.raises(StageError, match="incomplete or invalid worker observations"):
        _require_worker_observations(
            {
                "status": reason,
                "failure_type": failure_type,
                "pid": 1,
                "process_start": "observed-start",
                "rss_samples": 1,
                "max_rss_mb": 1024,
                "last_sampled_rss_kb": 10,
                "peak_sampled_rss_kb": 10,
            }
        )
