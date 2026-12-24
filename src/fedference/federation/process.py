from __future__ import annotations

import os
import queue
import selectors
import sys
import threading
from collections.abc import Callable, Iterator, Sequence
from concurrent.futures import Future
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass
from io import BytesIO
from multiprocessing import get_context, reduction, spawn, util
from multiprocessing.connection import Connection, _ConnectionBase, wait
from multiprocessing.context import BaseContext, SpawnProcess, get_spawning_popen, set_spawning_popen
from multiprocessing.process import BaseProcess
from multiprocessing.queues import Queue
from time import monotonic
from typing import Any, TypeVar, cast

import numpy as np

from fedference._validation import as_pmf_matrix
from fedference.aggregation import AggregationConfig, AggregationResult
from fedference.federation.server import FederationServer
from fedference.federation.worker import FederationWorker

if sys.platform == "win32":
    import _winapi
    import subprocess
    from multiprocessing.connection import BUFSIZE, arbitrary_address
    from multiprocessing.popen_spawn_win32 import Popen as _SpawnPopen
else:
    from multiprocessing import resource_tracker
    from multiprocessing.popen_spawn_posix import Popen as _SpawnPopen

DEFAULT_STARTUP_TIMEOUT = 15.0

_T = TypeVar("_T")


@dataclass(frozen=True)
class MultiprocessRoundResult:
    """Server diagnostics and ordered worker results from one process round."""

    server_aggregation: AggregationResult
    worker_consensuses: tuple[np.ndarray, ...]
    config: AggregationConfig
    n_workers: int
    bit_identical: bool

    def __post_init__(self) -> None:
        if not isinstance(self.config, AggregationConfig):
            raise ValueError("config must be an AggregationConfig")
        if self.n_workers != len(self.worker_consensuses) or self.n_workers <= 0:
            raise ValueError("worker_consensuses must contain one result per worker")
        if not isinstance(self.bit_identical, bool):
            raise ValueError("bit_identical must be a boolean")
        frozen_workers: list[np.ndarray] = []
        for consensus in self.worker_consensuses:
            copied = np.asarray(consensus, dtype=np.float64).copy()
            if copied.ndim != 1 or copied.size == 0 or not np.all(np.isfinite(copied)):
                raise ValueError("worker consensuses must be non-empty finite vectors")
            copied.setflags(write=False)
            frozen_workers.append(copied)
        object.__setattr__(self, "worker_consensuses", tuple(frozen_workers))

    @property
    def consensus(self) -> np.ndarray:
        """Return the server consensus broadcast to every worker."""
        return self.server_aggregation.consensus


def _worker_round(
    worker_id: int,
    belief: np.ndarray,
    request_queue: Any,
    response_queue: Any,
    result_queue: Any,
    ready_queue: Any,
    start: _ConnectionBase,
    startup_timeout: float,
    timeout: float,
) -> None:
    worker = FederationWorker(worker_id, request_queue, response_queue, timeout=timeout)
    with start:
        ready_queue.put(worker_id)
        if not start.poll(startup_timeout):
            return
        try:
            start.recv_bytes()
        except EOFError:
            return  # The parent closed the release pipe without admitting this round.
    worker.send_belief(belief)
    consensus = worker.receive_consensus(timeout=timeout)
    result_queue.put((worker_id, consensus))


class _RoundCancelled(Exception):
    """The caller was interrupted while the coordinator still owned the round."""


@contextmanager
def _wait_for_io(
    fd: int, event: int, cancelled: _ConnectionBase, deadline: float,
) -> Iterator[Callable[[], None]]:
    """Wait for progress on a POSIX pipe without losing the round deadline."""
    with selectors.DefaultSelector() as selector:
        selector.register(cancelled, selectors.EVENT_READ)
        selector.register(fd, event)

        def ready() -> None:
            remaining = deadline - monotonic()
            if remaining <= 0.0:
                raise queue.Empty
            events = selector.select(remaining)
            if any(key.fileobj is cancelled for key, _ in events):
                raise _RoundCancelled
            if not events:
                raise queue.Empty

        yield ready


class _RoundPopen(_SpawnPopen):
    """Keep multiprocessing's ambient child polling from becoming another reaper."""

    def __init__(self, process_obj: BaseProcess) -> None:
        self._owner = threading.get_ident()
        try:
            if sys.platform == "win32":
                self._launch_windows(process_obj)
            else:
                super().__init__(process_obj)
        except BaseException:
            # Win32 can fail serializing the process after creating it.
            with ExitStack() as reap:
                if getattr(self, "finalizer", None) is not None:
                    reap.callback(self.close)
                if hasattr(self, "sentinel"):
                    reap.callback(self.wait)
                    if not wait([self.sentinel], timeout=0):
                        self.kill()
            raise

    def _pickle_bootstrap(self, process_obj: BaseProcess, preparation: dict[str, Any]) -> BytesIO:
        bootstrap = BytesIO()
        set_spawning_popen(self)
        try:
            reduction.dump(preparation, bootstrap)
            reduction.dump(process_obj, bootstrap)
        finally:
            set_spawning_popen(None)
        return bootstrap

    if sys.platform == "win32":
        def _launch_windows(self, process_obj: BaseProcess) -> None:
            # Use the stdlib's spawn_main, which duplicates a synchronous byte
            # reader. Only the parent writer needs overlapped I/O.
            preparation = spawn.get_preparation_data(process_obj.name)
            handles = ExitStack()
            self.finalizer = util.Finalize(self, handles.close)
            address = arbitrary_address("AF_PIPE")
            pipe_access_outbound, pipe_reject_remote_clients = 0x2, 0x8
            writer = _winapi.CreateNamedPipe(
                address,
                pipe_access_outbound | _winapi.FILE_FLAG_OVERLAPPED | _winapi.FILE_FLAG_FIRST_PIPE_INSTANCE,
                _winapi.PIPE_WAIT | pipe_reject_remote_clients,
                1, BUFSIZE, 0, _winapi.NMPWAIT_WAIT_FOREVER, _winapi.NULL,
            )
            handles.callback(_winapi.CloseHandle, writer)
            reader = _winapi.CreateFile(
                address, _winapi.GENERIC_READ, 0, _winapi.NULL, _winapi.OPEN_EXISTING, 0, _winapi.NULL,
            )
            handles.callback(_winapi.CloseHandle, reader)
            _, status = _winapi.ConnectNamedPipe(writer, overlapped=True).GetOverlappedResult(True)
            assert status == 0

            cmd = spawn.get_command_line(parent_pid=os.getpid(), pipe_handle=reader)
            executable = spawn.get_executable()
            current = os.path.normcase(sys.executable)
            env: Any = None
            if os.path.normcase(executable) == current != os.path.normcase(sys._base_executable):
                # Preserve multiprocessing's venv launcher bypass.
                cmd[0] = executable = sys._base_executable
                env = os.environ.copy()
                env["__PYVENV_LAUNCHER__"] = sys.executable
            startup = subprocess.STARTUPINFO(dwFlags=getattr(subprocess, "STARTF_FORCEOFFFEEDBACK", 0))
            handle, thread, self.pid, _ = _winapi.CreateProcess(
                executable, subprocess.list2cmdline(cmd), None, None, False, 0, env, None, startup,
            )
            self._handle = self.sentinel = handle
            self.returncode = None
            handles.callback(_winapi.CloseHandle, handle)
            _winapi.CloseHandle(thread)
            self._bootstrap = writer, self._pickle_bootstrap(process_obj, preparation)

        @staticmethod
        def _write_windows_bootstrap(
            fd: int, data: memoryview, cancelled: _ConnectionBase, deadline: float,
        ) -> None:
            offset = 0
            while offset < len(data):
                if cancelled.poll():
                    raise _RoundCancelled
                if monotonic() >= deadline:
                    raise queue.Empty
                with data[offset:offset + BUFSIZE] as chunk:
                    operation, status = _winapi.WriteFile(fd, chunk, overlapped=True)
                    try:
                        if status == _winapi.ERROR_IO_PENDING:
                            try:
                                ready = wait([cancelled, operation.event], deadline - monotonic())
                                if cancelled in ready:
                                    raise _RoundCancelled
                                if not ready:
                                    raise queue.Empty
                            except BaseException as exc:
                                # Retire the overlapped operation before freeing
                                # its buffer or unwinding to process teardown.
                                try:
                                    operation.cancel()
                                    operation.GetOverlappedResult(True)
                                except OSError as cleanup_error:
                                    exc.add_note(f"bootstrap write cleanup failed: {cleanup_error!r}")
                                raise
                        written, status = operation.GetOverlappedResult(True)
                        if status:
                            raise OSError(f"Windows bootstrap write failed (error {status})")
                    finally:
                        del operation
                offset += written

    else:
        def _launch(self, process_obj: BaseProcess) -> None:
            # Process.start() registers the child before any bootstrap writes.
            tracker_fd = resource_tracker.getfd()
            self._fds.append(tracker_fd)
            preparation = spawn.get_preparation_data(process_obj.name)
            bootstrap = self._pickle_bootstrap(process_obj, preparation)

            parent_fds: list[int] = []
            try:
                with ExitStack() as child_ends:
                    parent_r, child_w = os.pipe()
                    parent_fds.append(parent_r)
                    child_ends.callback(os.close, child_w)
                    child_r, parent_w = os.pipe()
                    parent_fds.append(parent_w)
                    child_ends.callback(os.close, child_r)
                    os.set_blocking(parent_w, False)
                    cmd = spawn.get_command_line(tracker_fd=tracker_fd, pipe_handle=child_r)
                    self._fds.extend((child_r, child_w))
                    self.pid = util.spawnv_passfds(spawn.get_executable(), cmd, self._fds)
                    self.sentinel = parent_r
                    self._bootstrap = parent_w, bootstrap
            finally:
                if parent_fds:
                    # The writer also supplies the child's parent-liveness sentinel.
                    self.finalizer = util.Finalize(self, util.close_fds, parent_fds)

    def send_bootstrap(self, cancelled: _ConnectionBase, deadline: float) -> None:
        fd, bootstrap = self._bootstrap
        del self._bootstrap
        with bootstrap, bootstrap.getbuffer() as data:
            if sys.platform == "win32":
                self._write_windows_bootstrap(fd, data, cancelled, deadline)
                return
            with _wait_for_io(fd, selectors.EVENT_WRITE, cancelled, deadline) as ready:
                offset = 0
                while offset < len(data):
                    ready()
                    try:
                        offset += os.write(fd, data[offset:])
                    except BlockingIOError:
                        continue

    def poll(self, flag: int | None = None) -> int | None:
        if threading.get_ident() != self._owner:
            # Process.start() and active_children() poll the global registry.
            return self.returncode
        if sys.platform == "win32" or flag is None:
            return super().poll()
        return super().poll(flag)

    def wait(self, timeout: float | None = None) -> int | None:
        if threading.get_ident() == self._owner:
            return super().wait(timeout)
        if self.returncode is None:
            wait([self.sentinel], timeout)
        return self.returncode


class _RoundProcess(SpawnProcess):
    @staticmethod
    def _Popen(process_obj: BaseProcess) -> _RoundPopen:
        return _RoundPopen(process_obj)

    def send_bootstrap(self, cancelled: _ConnectionBase, deadline: float) -> None:
        cast(_RoundPopen, self._popen).send_bootstrap(cancelled, deadline)


@dataclass(frozen=True)
class _SpawnPipe:
    connection: _ConnectionBase

    def __reduce__(self) -> tuple[type[_ConnectionBase], tuple[int, bool, bool]]:
        popen = get_spawning_popen()
        assert popen is not None
        connection = self.connection
        handle = popen.duplicate_for_child(connection.fileno())
        return type(connection), (handle, connection.readable, connection.writable)


class _RoundQueue(Queue):
    def __init__(self, *, ctx: BaseContext) -> None:
        try:
            super().__init__(ctx=ctx)
        except BaseException:
            try:
                if hasattr(self, "_reader"):
                    # Queue constructs its pipe before acquiring its locks/semaphore.
                    with self._reader, self._writer:
                        pass
            finally:
                self._release_synchronizers()
            raise

    def _release_synchronizers(self) -> None:
        # The queue can outlive disposal in a traceback. Drop its native
        # semaphore handles explicitly; on macOS these also occupy FD slots.
        for name in ("_rlock", "_wlock", "_sem"):
            self.__dict__.pop(name, None)

    def __getstate__(self) -> Any:
        state: Any = super().__getstate__()
        if sys.platform == "win32":
            # The default pipe reducer leaves a duplicate in the parent until
            # the child imports and takes it. A killed import may never take it.
            return tuple(_SpawnPipe(arg) if isinstance(arg, _ConnectionBase) else arg for arg in state)
        return state


class _RoundConnection(Connection):
    """Borrow a POSIX queue's reader, retaining the stdlib framing."""

    def __init__(self, fd: int, ready: Callable[[], None]) -> None:
        super().__init__(fd, writable=False)
        self._ready = ready

    def _close(self) -> None:
        # The queue, not this view, owns the descriptor.
        pass

    def _recv(self, size: int, read: Callable[[int, int], bytes] = os.read) -> BytesIO:
        def read_ready(fd: int, count: int) -> bytes:
            self._ready()
            return read(fd, count)

        return super()._recv(size, read=read_ready)


@dataclass(frozen=True)
class _RoundReader:
    channel: Any
    cancelled: _ConnectionBase

    def get(self, timeout: float) -> Any:
        reader = self.channel._reader
        if sys.platform != "win32":
            # Only the owner reads this queue. A readable pipe guarantees one
            # read can progress, not that a full frame has reached the pipe.
            fd = reader.fileno()
            with _wait_for_io(
                fd, selectors.EVENT_READ, self.cancelled, monotonic() + timeout,
            ) as ready, _RoundConnection(fd, ready) as connection:
                payload = connection.recv_bytes()
            self.channel._sem.release()
            return reduction.ForkingPickler.loads(payload)
        readable = wait([self.cancelled, reader], timeout)
        if self.cancelled in readable:
            raise _RoundCancelled
        if not readable:
            raise queue.Empty
        return self.channel.get()


def _run_owned(run: Callable[[_ConnectionBase], _T]) -> _T:
    # Some CPython versions still allow starts in user atexit callbacks, after
    # threading has already begun its non-daemon shutdown.
    if threading._SHUTTING_DOWN:
        raise RuntimeError("cannot start federation round owner thread during interpreter shutdown")

    # Spawn, waitpid bookkeeping and queue feeder finalizers all run off the
    # signal-handling thread. The caller waits for disposal even on interruption.
    handoff = threading.Lock()
    authorized = interrupted = False
    cancellation: tuple[_ConnectionBase, _ConnectionBase] | None = None
    completion: Future[_T] = Future()

    def own() -> None:
        nonlocal cancellation
        try:
            with handoff:
                if not authorized:
                    return
                if interrupted:
                    raise _RoundCancelled
                # Acquire both ends only after Thread.start() succeeds. A
                # failed or interrupted launch leaves no pipe for the caller.
                cancellation = get_context("spawn").Pipe(duplex=False)
                cancelled, cancel = cancellation
            try:
                result = run(cancelled)
            finally:
                with handoff, cancelled, cancel:
                    cancellation = None
        except BaseException as exc:
            completion.set_exception(exc)
        else:
            completion.set_result(result)

    owner = threading.Thread(target=own, name="fedference-round-owner", daemon=False)
    try:
        with handoff:
            owner.start()
            authorized = True
        return completion.result()
    except BaseException as interrupt:
        if not authorized:
            raise
        while True:
            try:
                with handoff:
                    interrupted = True
                    if cancellation is not None:
                        cancelled, cancel = cancellation
                        # The owner never consumes this message. A retry after
                        # an interrupted send can see it rather than send again.
                        if not cancelled.poll():
                            cancel.send_bytes(b"\x01")
                error = completion.exception()
            except BaseException:
                continue
            break
        if error is not None and error is not interrupt:
            for note in getattr(error, "__notes__", ()):
                interrupt.add_note(note)
        raise


def _stop_processes(
    processes: Sequence[SpawnProcess],
    timeout: float,
    *,
    graceful: bool,
    cancelled: _ConnectionBase | None,
) -> None:
    def pending_after(
        children: Sequence[SpawnProcess], budget: float,
    ) -> list[SpawnProcess]:
        deadline = monotonic() + budget
        for child in children:
            child.join(timeout=max(0.0, deadline - monotonic()))
        return [child for child in children if child.exitcode is None]

    pending: Sequence[SpawnProcess] = processes
    try:
        if graceful:
            deadline = monotonic() + timeout * len(processes)
            for child in processes:
                waitables = [child.sentinel] if cancelled is None else [cancelled, child.sentinel]
                ready = wait(waitables, timeout=max(0.0, deadline - monotonic()))
                if not ready or cancelled in ready:
                    break
                # The sentinel is ready; now collect the native exit status.
                child.join()
        pending = pending_after(processes, 0.0)
        if pending:
            with ExitStack() as terminate:
                for child in pending:
                    if not wait([child.sentinel], timeout=0):
                        terminate.callback(child.terminate)
            pending = pending_after(pending, min(timeout, 0.5))
    finally:
        if pending:
            with ExitStack() as reap:
                for child in pending:
                    # A force-killed child may still be in a kernel wait. Retain it
                    # until waitpid records its exit, however long that takes.
                    reap.callback(child.join)
                for child in pending:
                    if not wait([child.sentinel], timeout=0):
                        reap.callback(child.kill)


def _finish_round(
    start_pipes: Sequence[tuple[_ConnectionBase, _ConnectionBase]],
    processes: Sequence[SpawnProcess],
    timeout: float,
    transport_queues: Sequence[Any],
    *,
    graceful: bool,
    cancelled: _ConnectionBase | None = None,
) -> list[int | None]:
    with ExitStack() as disposal:
        for channel in transport_queues:
            if isinstance(channel, _RoundQueue):
                disposal.callback(channel._release_synchronizers)
            # No feeder, or a feeder that stopped on EPIPE, leaves pipe ends
            # for the parent to close explicitly.
            disposal.callback(channel._reader.close)
            disposal.callback(channel._writer.close)
            disposal.callback(channel.join_thread)
        for channel in transport_queues:
            disposal.callback(channel.close)
        for process in processes:
            disposal.callback(process.close)
        try:
            with ExitStack() as release:
                for reader, writer in start_pipes:
                    release.callback(reader.close)
                    release.callback(writer.close)
        finally:
            _stop_processes(processes, timeout, graceful=graceful, cancelled=cancelled)
        return [process.exitcode for process in processes]


def run_multiprocess_round_result(
    local_posteriors: Sequence[np.ndarray] | None = None,
    *,
    robustness: float | None = None,
    config: AggregationConfig | None = None,
    timeout: float = 5.0,
    startup_timeout: float | None = None,
) -> MultiprocessRoundResult:
    """Run one spawned-process round and return complete server diagnostics.

    The server and workers exchange serialized beliefs through multiprocessing
    queues. A result is returned only after clean child exit and exact agreement
    between the server and every worker. ``timeout`` bounds each transport
    queue operation. ``startup_timeout`` separately bounds the wait for all
    spawned workers to import, load their input and announce readiness.
    No worker sends a belief or starts waiting for consensus before the
    parent admits the full set. The startup budget includes process launch.
    The default is at least ``DEFAULT_STARTUP_TIMEOUT`` so macOS spawn
    latency cannot consume the transport timeout under normal system load.
    A failed or interrupted round finishes reaping its workers and disposing
    of its queues before reporting the error. A round cannot start during
    interpreter thread shutdown.

    The helper deliberately uses the ``spawn`` start method on every platform.
    Call it from an importable Python file and protect the invoking entry point
    with ``if __name__ == "__main__":``. An unguarded module body, ``python -c``
    snippet, or equivalent non-importable interactive entry point can recursively
    start children or fail during worker bootstrap.
    """
    if local_posteriors is None:
        raise TypeError("local_posteriors is required")
    raw_local_posteriors = tuple(local_posteriors)
    if not raw_local_posteriors:
        raise ValueError("beliefs must be non-empty (local_posteriors is the canonical name)")
    as_pmf_matrix(raw_local_posteriors, name="local_posteriors")
    # Preserve caller mass on protocol v1. The server normalizes each received
    # categorical row exactly once through aggregate_result.
    belief_arrays = tuple(
        np.asarray(local_posterior, dtype=np.float64)
        for local_posterior in raw_local_posteriors
    )
    if config is not None and not isinstance(config, AggregationConfig):
        raise ValueError("config must be an AggregationConfig or None")
    if config is not None and robustness is not None:
        raise ValueError("config and compatibility robustness are mutually exclusive")
    if (
        isinstance(timeout, bool)
        or not isinstance(timeout, (int, float, np.integer, np.floating))
        or not np.isfinite(timeout)
        or timeout <= 0.0
    ):
        raise ValueError("timeout must be finite and positive")
    if startup_timeout is None:
        startup_timeout = max(float(timeout), DEFAULT_STARTUP_TIMEOUT)
    elif (
        isinstance(startup_timeout, bool)
        or not isinstance(startup_timeout, (int, float, np.integer, np.floating))
        or not np.isfinite(startup_timeout)
        or startup_timeout <= 0.0
    ):
        raise ValueError("startup_timeout must be finite and positive")
    return _run_owned(
        lambda cancelled: _run_process_round(
            belief_arrays, robustness, config, float(timeout), float(startup_timeout), cancelled,
        ),
    )


def _run_process_round(
    belief_arrays: tuple[np.ndarray, ...],
    robustness: float | None,
    config: AggregationConfig | None,
    timeout: float,
    startup_timeout: float,
    cancelled: _ConnectionBase,
) -> MultiprocessRoundResult:
    context = get_context("spawn")
    n_workers = len(belief_arrays)
    transport_queues: list[_RoundQueue] = []
    start_pipes: list[tuple[_ConnectionBase, _ConnectionBase]] = []
    started_processes: list[SpawnProcess] = []

    def acquire_queue() -> _RoundQueue:
        channel = _RoundQueue(ctx=context)
        transport_queues.append(channel)
        return channel

    worker_consensus_by_id: dict[int, np.ndarray] = {}
    round_error: BaseException | None = None
    admitted = False
    try:
        if sys.platform != "win32":
            # Start the shared tracker before SemLock creates a native handle
            # that a tracker-startup error could retain in its traceback.
            resource_tracker.ensure_running()
        request_queue = acquire_queue()
        response_queues = {worker_id: acquire_queue() for worker_id in range(n_workers)}
        result_queue = acquire_queue()
        ready_queue = acquire_queue()
        for _ in belief_arrays:
            start_pipes.append(context.Pipe(duplex=False))
        requests = _RoundReader(request_queue, cancelled)
        readiness = _RoundReader(ready_queue, cancelled)
        results = _RoundReader(result_queue, cancelled)

        startup_deadline = monotonic() + startup_timeout
        for worker_id, belief in enumerate(belief_arrays):
            if cancelled.poll():
                raise _RoundCancelled
            if monotonic() >= startup_deadline:
                raise TimeoutError("multiprocess federation worker startup timed out")
            start, _ = start_pipes[worker_id]
            response: Any = response_queues[worker_id]
            process = _RoundProcess(
                target=_worker_round,
                args=(
                    worker_id, belief, request_queue, response, result_queue, ready_queue,
                    _SpawnPipe(start) if sys.platform == "win32" else start, startup_timeout, timeout,
                ),
            )
            process.start()
            started_processes.append(process)
            # Bootstrap writes honor the startup deadline even if a reader stays open.
            process.send_bootstrap(cancelled, startup_deadline)
            start.close()
            # This queue carries only consensus, after admission.
            response._ignore_epipe = True
            response._reader.close()
        ready_worker_ids: set[int] = set()
        while len(ready_worker_ids) < n_workers:
            remaining = startup_deadline - monotonic()
            if remaining <= 0.0:
                raise TimeoutError(
                    "multiprocess federation worker startup timed out"
                )
            worker_id = readiness.get(timeout=remaining)
            if (
                isinstance(worker_id, bool)
                or not isinstance(worker_id, (int, np.integer))
                or int(worker_id) not in range(n_workers)
            ):
                raise RuntimeError("multiprocess worker announced an invalid id")
            worker_id = int(worker_id)
            if worker_id in ready_worker_ids:
                raise RuntimeError(
                    f"multiprocess worker announced duplicate id: {worker_id}"
                )
            ready_worker_ids.add(worker_id)
        server = FederationServer(
            n_workers=n_workers,
            robustness=robustness,
            timeout=timeout,
            config=config,
        )
        if cancelled.poll():
            raise _RoundCancelled
        if monotonic() >= startup_deadline:
            raise TimeoutError("multiprocess federation worker startup timed out")
        # A release is a one-way message, never a wait for child acknowledgments.
        for _, release in start_pipes:
            release.send_bytes(b"\x01")
            release.close()
        admitted = True
        server_result = server.run_round_result(
            requests,
            response_queues,
            timeout=timeout,
        )
        for _ in range(n_workers):
            worker_id, child_consensus = results.get(timeout=timeout)
            if (
                isinstance(worker_id, bool)
                or not isinstance(worker_id, (int, np.integer))
                or int(worker_id) not in range(n_workers)
            ):
                raise RuntimeError("multiprocess worker returned an invalid id")
            worker_id = int(worker_id)
            if worker_id in worker_consensus_by_id:
                raise RuntimeError(
                    f"multiprocess worker returned duplicate id: {worker_id}"
                )
            worker_consensus_by_id[worker_id] = child_consensus
    except BaseException as exc:
        round_error = exc
        if isinstance(exc, queue.Empty):
            stage = "round" if admitted else "worker startup"
            round_error = TimeoutError(f"multiprocess federation {stage} timed out")
            raise round_error from exc
        raise
    finally:
        try:
            exit_codes = _finish_round(
                start_pipes,
                started_processes,
                timeout,
                transport_queues,
                graceful=round_error is None,
                cancelled=cancelled,
            )
        except Exception as exc:
            if round_error is None:
                raise
            cleanup_error: BaseException | None = exc
            while cleanup_error is not None and cleanup_error is not round_error:
                round_error.add_note(
                    f"multiprocess federation cleanup failed: {cleanup_error!r}"
                )
                cleanup_error = cleanup_error.__context__

    failed = [code for code in exit_codes if code != 0]
    if failed:
        raise RuntimeError(f"worker process exit codes: {failed}")
    ordered_workers = tuple(worker_consensus_by_id[worker_id] for worker_id in range(n_workers))
    bit_identical = all(
        np.array_equal(server_result.consensus, child)
        for child in ordered_workers
    )
    if not bit_identical:
        raise RuntimeError("worker consensus did not match server consensus")
    return MultiprocessRoundResult(
        server_aggregation=server_result,
        worker_consensuses=ordered_workers,
        config=server.config,
        n_workers=n_workers,
        bit_identical=bit_identical,
    )


def run_multiprocess_round(
    local_posteriors: Sequence[np.ndarray] | None = None,
    *,
    robustness: float | None = None,
    config: AggregationConfig | None = None,
    timeout: float = 5.0,
    startup_timeout: float | None = None,
) -> np.ndarray:
    """Run one process round and return the legacy consensus array."""
    return run_multiprocess_round_result(
        local_posteriors,
        robustness=robustness,
        config=config,
        timeout=timeout,
        startup_timeout=startup_timeout,
    ).consensus


__all__ = [
    "MultiprocessRoundResult",
    "run_multiprocess_round",
    "run_multiprocess_round_result",
]
