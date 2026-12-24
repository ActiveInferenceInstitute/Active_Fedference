"""End-to-end federation transport tests.

Uses threading-safe ``queue.Queue`` and a single-machine OS-process helper to
exercise the worker -> server -> worker round trip and assert bit-identity to
the in-process ``robust_aggregate`` call. The bit-identity rests on the lossless
float64 serialization in :mod:`fedference.federation.transport`.
"""

import os
import queue
import signal
import subprocess
import sys
from _thread import interrupt_main
from concurrent.futures import Future
from multiprocessing import active_children, get_context
from multiprocessing.connection import _ConnectionBase, wait
from pathlib import Path
from textwrap import dedent
from threading import Thread
from time import monotonic, sleep
from types import FrameType
from typing import Any

import numpy as np
import pytest

from fedference.aggregation import robust_aggregate
from fedference.federation import FederationServer, FederationWorker, run_multiprocess_round
from fedference.federation.transport import (
    deserialize_belief,
    deserialize_result,
    serialize_belief,
    serialize_result,
)

pytestmark = pytest.mark.integration


def _make_beliefs(n_agents: int = 5, seed: int = 0) -> tuple[list[np.ndarray], int]:
    n_s = 9
    true_s = 3
    wrong_s = 7
    beliefs = [np.full(n_s, 0.07) for _ in range(n_agents)]
    for b in beliefs:
        b[true_s] = 0.44
    b_adv = np.full(n_s, 0.02)
    b_adv[wrong_s] = 0.84
    beliefs[0] = b_adv
    beliefs[1] = b_adv.copy()
    return beliefs, true_s


def test_federation_bit_identical_to_inprocess():
    beliefs, true_s = _make_beliefs()
    ref = robust_aggregate(beliefs, robustness=0.0).consensus
    rq = queue.Queue()
    rqs = {i: queue.Queue() for i in range(5)}
    workers = [FederationWorker(i, rq, rqs[i]) for i in range(5)]
    server = FederationServer(n_workers=5, robustness=0.0)
    for w, b in zip(workers, beliefs):
        w.send_belief(b)
    fed = server.run_round(rq, rqs)
    assert np.array_equal(ref, fed), f"not bit-identical: max diff={np.max(np.abs(ref - fed))}"


def test_federation_robust_bit_identical():
    beliefs, _ = _make_beliefs()
    ref = robust_aggregate(beliefs, robustness=1.5).consensus
    rq = queue.Queue()
    rqs = {i: queue.Queue() for i in range(5)}
    server = FederationServer(n_workers=5, robustness=1.5)
    workers = [FederationWorker(i, rq, rqs[i]) for i in range(5)]
    for w, b in zip(workers, beliefs):
        w.send_belief(b)
    fed = server.run_round(rq, rqs)
    assert np.allclose(ref, fed, rtol=0, atol=0)


def test_federation_robust_bit_identical_when_workers_arrive_out_of_order():
    beliefs, _ = _make_beliefs()
    ref = robust_aggregate(beliefs, robustness=1.5).consensus
    rq = queue.Queue()
    rqs = {i: queue.Queue() for i in range(5)}
    server = FederationServer(n_workers=5, robustness=1.5)
    workers = [FederationWorker(i, rq, rqs[i]) for i in range(5)]
    for worker, belief in reversed(list(zip(workers, beliefs))):
        worker.send_belief(belief)
    fed = server.run_round(rq, rqs)
    assert np.array_equal(ref, fed)


def test_serialization_round_trip():
    rng = np.random.default_rng(7)
    for _ in range(10):
        b = rng.dirichlet(np.ones(9))
        rt = deserialize_belief(serialize_belief(b))
        assert np.array_equal(b, rt)


def test_result_serialization_round_trip():
    rng = np.random.default_rng(8)
    c = rng.dirichlet(np.ones(9))
    w = rng.dirichlet(np.ones(5))
    rt = deserialize_result(serialize_result(c, w))
    assert np.array_equal(c, rt["consensus"])
    assert np.array_equal(w, rt["agent_weights"])


def test_queue_transport_contract_is_exposed():
    from fedference import federation

    assert hasattr(federation, "FederationServer")
    assert hasattr(federation, "FederationWorker")
    assert hasattr(federation, "run_multiprocess_round")


def test_multiprocess_round_bit_identical_to_inprocess():
    beliefs, _ = _make_beliefs()
    ref = robust_aggregate(beliefs, robustness=0.0).consensus
    fed = run_multiprocess_round(beliefs, robustness=0.0, timeout=5.0)
    assert np.array_equal(ref, fed)


def test_multiprocess_round_robust_bit_identical_to_inprocess():
    beliefs, _ = _make_beliefs()
    ref = robust_aggregate(beliefs, robustness=1.5).consensus
    fed = run_multiprocess_round(beliefs, robustness=1.5, timeout=5.0)
    assert np.array_equal(ref, fed)


def test_multiprocess_round_rejects_empty_beliefs():
    with pytest.raises(ValueError, match="beliefs must be non-empty"):
        run_multiprocess_round([], timeout=5.0)


# --- Worker/server unit paths (in-process, deterministic) ---------------------
# The multiprocess tests above exercise FederationWorker.receive_consensus only
# inside spawned children, so those lines are invisible to the parent-process
# coverage tracer. These in-process tests bind the same round-trip and the
# timeout / duplicate-id error paths directly.


def test_worker_receive_consensus_matches_server_broadcast():
    """A worker's received consensus is bit-identical to the server's result."""
    beliefs, _ = _make_beliefs()
    rq = queue.Queue()
    rqs = {i: queue.Queue() for i in range(5)}
    workers = [FederationWorker(i, rq, rqs[i]) for i in range(5)]
    server = FederationServer(n_workers=5, robustness=1.5)
    for w, b in zip(workers, beliefs):
        w.send_belief(b)
    server_consensus = server.run_round(rq, rqs)
    for w in workers:
        received = w.receive_consensus(timeout=5.0)
        assert np.array_equal(received, server_consensus)
        assert np.array_equal(w.consensus, server_consensus)


def test_worker_receive_consensus_times_out_and_raises(caplog):
    """No server response within the timeout raises queue.Empty and warns."""
    worker = FederationWorker(0, queue.Queue(), queue.Queue(), timeout=0.05)
    with caplog.at_level("WARNING"):
        with pytest.raises(queue.Empty):
            worker.receive_consensus()
    assert worker.consensus is None
    assert any("timed out waiting for consensus" in r.message for r in caplog.records)


def test_server_run_round_times_out_when_a_worker_never_sends(caplog):
    """A missing worker belief makes run_round raise queue.Empty with a warning."""
    rq = queue.Queue()
    rqs = {0: queue.Queue()}
    server = FederationServer(n_workers=1, robustness=0.0, timeout=0.05)
    with caplog.at_level("WARNING"):
        with pytest.raises(queue.Empty):
            server.run_round(rq, rqs)
    assert any("timed out waiting for worker" in r.message for r in caplog.records)


def test_server_run_round_rejects_duplicate_worker_id():
    """Two beliefs tagged with the same worker id are rejected, not silently fused."""
    beliefs, _ = _make_beliefs(n_agents=2)
    rq = queue.Queue()
    rqs = {0: queue.Queue(), 1: queue.Queue()}
    first = FederationWorker(0, rq, rqs[0])
    duplicate = FederationWorker(0, rq, rqs[0])
    first.send_belief(beliefs[0])
    duplicate.send_belief(beliefs[1])
    server = FederationServer(n_workers=2, robustness=0.0, timeout=1.0)
    with pytest.raises(ValueError, match="duplicate worker id"):
        server.run_round(rq, rqs)


def test_server_rejects_unknown_worker_and_response_queue_sets() -> None:
    belief = np.asarray([0.5, 0.5])
    request: queue.Queue = queue.Queue()
    request.put((2, serialize_belief(belief)))
    server = FederationServer(n_workers=1, robustness=0.0)
    with pytest.raises(ValueError, match="worker id"):
        server.run_round(request, {0: queue.Queue()})

    with pytest.raises(ValueError, match="exactly one queue"):
        server.run_round(queue.Queue(), {1: queue.Queue()})


def test_federation_timeouts_reject_boolean_values() -> None:
    with pytest.raises(ValueError, match="timeout"):
        FederationServer(n_workers=1, timeout=True)
    with pytest.raises(ValueError, match="startup_timeout"):
        run_multiprocess_round(
            [np.asarray([0.5, 0.5])], timeout=1.0, startup_timeout=True
        )


def test_federation_adapters_reject_non_configuration_objects() -> None:
    invalid: Any = {"method": "naive"}
    with pytest.raises(ValueError, match="config must be an AggregationConfig"):
        FederationServer(n_workers=1, config=invalid)
    with pytest.raises(ValueError, match="config must be an AggregationConfig"):
        run_multiprocess_round([np.asarray([0.5, 0.5])], config=invalid)
    with pytest.raises(ValueError, match="timeout"):
        run_multiprocess_round([np.asarray([0.5, 0.5])], timeout=True)


def test_federation_transport_boundary_is_explicit_not_cross_host():
    """Enforce the transport's documented boundary in code, not only in prose.

    The federation subpackage includes queue, OS-process, and loopback-TCP
    adapters whose consensus is bit-identical to the in-process
    ``robust_aggregate`` call; true multi-machine deployment is explicitly
    deferred to a separate transport adapter. This test keeps the landed
    network slice visible while preventing a cross-host overclaim.
    """
    from fedference import federation

    doc = (federation.__doc__ or "").lower()
    assert "multi-machine" in doc
    assert "separate transport adapter" in doc
    assert "loopback-tcp" in doc
    assert hasattr(federation, "run_socket_round")
    for forbidden in ("TcpTransport", "SocketServer", "GrpcServer", "HttpTransport"):
        assert not hasattr(federation, forbidden)


@pytest.mark.parametrize("admit", [False, True])
def test_worker_waits_for_parent_before_transport(admit: bool) -> None:
    """Exercise both outcomes with the real worker and process queues."""
    from fedference.federation.process import _worker_round

    context = get_context("spawn")
    requests, responses, results, ready = (context.Queue() for _ in range(4))
    start, release = context.Pipe(duplex=False)
    belief = np.array([0.25, 0.75])
    worker = context.Process(
        target=_worker_round,
        args=(0, belief, requests, responses, results, ready, start, 20.0, 5.0),
    )
    worker.start()
    start.close()
    try:
        assert ready.get(timeout=20.0) == 0
        with pytest.raises(queue.Empty):
            requests.get(timeout=0.2)
        if admit:
            server = FederationServer(n_workers=1, robustness=0.0)
            release.send_bytes(b"\x01")
            release.close()
            expected = server.run_round_result(requests, {0: responses}, timeout=5.0)
            worker_id, consensus = results.get(timeout=5.0)
            assert worker_id == 0
            np.testing.assert_array_equal(consensus, expected.consensus)
        else:
            release.close()
        worker.join(timeout=5.0)
        assert worker.exitcode == 0
        for channel in (requests, results):
            with pytest.raises(queue.Empty):
                channel.get_nowait()
    finally:
        release.close()
        if worker.is_alive():
            worker.kill()
            worker.join(timeout=5.0)
        worker.close()
        for channel in (requests, responses, results, ready):
            channel.close()
            channel.join_thread()
            channel._reader.close()
            channel._writer.close()


def _send_belief_without_reading_response(requests: Any, response: Any) -> None:
    FederationWorker(0, requests, response).send_belief(np.array([0.25, 0.75]))
    sleep(20.0)  # Keep the real response pipe open without draining it.


def test_failed_round_reaps_only_owned_worker_and_stops_feeder() -> None:
    from fedference.federation.process import _finish_round

    context = get_context("spawn")
    requests = context.Queue()
    responses = {i: context.Queue() for i in range(2)}
    responses[0]._ignore_epipe = True  # Match the process adapter's response pipe.
    channels = (requests, *responses.values())
    worker = context.Process(
        target=_send_belief_without_reading_response,
        args=(requests, responses[0]),
    )
    unrelated = context.Process(target=sleep, args=(20.0,))
    timeout = 0.1
    finished: Future[list[int | None]] = Future()

    def finish() -> None:
        try:
            codes = _finish_round((), [worker], timeout, channels, graceful=False)
        except BaseException as exc:
            finished.set_exception(exc)
        else:
            finished.set_result(codes)

    try:
        if os.name == "posix":
            # Inherit the block before the child imports numerical libraries and starts threads.
            mask = signal.pthread_sigmask(signal.SIG_BLOCK, {signal.SIGTERM})
            try:
                worker.start()
            finally:
                signal.pthread_sigmask(signal.SIG_SETMASK, mask)
        else:
            worker.start()
        unrelated.start()
        assert requests._reader.poll(5.0)
        with pytest.raises(queue.Empty):
            FederationServer(n_workers=2).run_round_result(requests, responses, timeout=timeout)
        assert not requests._reader.poll()

        # A marker from the same producer can arrive first only if no consensus was sent.
        for response in responses.values():
            response.put(None)
            assert response.get(timeout=5.0) is None

        # Leave this feeder with a write larger than the pipe while only the owned
        # worker can read it, as after a failed exchange with a pending response.
        response = responses[0]
        response.put(bytes(2 * 1024 * 1024))
        assert response._reader.poll(5.0)
        response._reader.close()
        feeder = response._thread
        assert worker.is_alive()

        Thread(target=finish, daemon=True).start()
        (exit_code,) = finished.result(timeout=5.0)
        if os.name == "posix":
            assert exit_code == -signal.SIGKILL
        else:
            assert exit_code not in (None, 0)
        assert unrelated.is_alive()
        assert not feeder.is_alive()
        assert response._writer.closed
    finally:
        for child in active_children():
            if child in (worker, unrelated):
                child.kill()
                child.join(timeout=5.0)
                child.close()
        for channel in channels:
            channel.cancel_join_thread()
            channel.close()
            channel._reader.close()
            channel._writer.close()


def test_expired_startup_aborts_without_a_partial_round() -> None:
    before = {child.pid for child in active_children()}
    with pytest.raises(TimeoutError, match="worker startup"):
        run_multiprocess_round([np.array([0.25, 0.75])], timeout=5.0, startup_timeout=1e-9)
    assert {child.pid for child in active_children()} <= before


def test_dead_startup_waiter_does_not_strand_late_worker(tmp_path: Path) -> None:
    """A child exits from startup while its sibling is still in the spawn import."""
    script = tmp_path / "abrupt_startup.py"
    script.write_text(dedent("""\
        import os
        import sys
        from multiprocessing import active_children
        from multiprocessing.synchronize import Condition
        from pathlib import Path
        from time import sleep

        import numpy as np

        from fedference.federation import run_multiprocess_round
        from fedference.federation.process import _worker_round

        root = Path(__file__).parent

        def exit_from_startup():
            (root / "waiter_exited").touch()
            os._exit(17)

        def on_registered_sleeper(frame, event, arg):
            # With a barrier, die after registering as a sleeper and releasing its lock.
            if (event == "c_call" and frame.f_code is Condition.wait.__code__
                and arg is frame.f_locals["self"]._wait_semaphore.acquire):
                exit_from_startup()

        def on_startup_wait(frame, event, arg):
            caller = frame.f_back
            if (event == "call" and caller is not None
                and caller.f_code is _worker_round.__code__
                and frame.f_code.co_name in {"poll", "wait"}):
                sys.setprofile(None)
                ready = caller.f_locals["ready_queue"]
                ready.close()
                ready.join_thread()
                if frame.f_code.co_name == "poll":
                    exit_from_startup()
                sys.setprofile(on_registered_sleeper)

        if __name__ == "__mp_main__":
            try:
                (root / "first_import").touch(exist_ok=False)
            except FileExistsError:
                (root / "late_import").touch()
                sleep(10.0)
                os._exit(18)
            else:
                sys.setprofile(on_startup_wait)
        elif __name__ == "__main__":
            before = set(active_children())
            # The late import must not block the coordinator's large bootstrap write.
            belief = np.full(2**18, 2.0**-18)
            try:
                run_multiprocess_round([belief, belief], timeout=0.25, startup_timeout=5.0)
            except TimeoutError as exc:
                assert "worker startup" in str(exc), exc
            else:
                raise AssertionError("incomplete startup returned consensus")
            assert (root / "waiter_exited").is_file()
            assert (root / "late_import").is_file()
            assert set(active_children()) <= before
        """), encoding="utf-8")
    src = Path(__file__).resolve().parents[2] / "src"
    result = subprocess.run(
        [sys.executable, str(script)],
        env={**os.environ, "PYTHONPATH": str(src)},
        capture_output=True, text=True, timeout=12.0, check=False,
    )
    assert result.returncode == 0, result.stderr


def _run_round_driver(tmp_path: Path, source: str, *args: str) -> str:
    script = tmp_path / "round_driver.py"
    script.write_text(dedent(source), encoding="utf-8")
    src = Path(__file__).resolve().parents[2] / "src"
    with subprocess.Popen(
        [sys.executable, str(script), *args],
        env={**os.environ, "PYTHONPATH": str(src)},
        start_new_session=os.name == "posix", stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
    ) as driver:
        try:
            _, stderr = driver.communicate(timeout=12.0)
        except subprocess.TimeoutExpired:
            if os.name == "posix":
                try:
                    os.killpg(driver.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            else:
                driver.kill()
            driver.communicate()
            raise
    assert driver.returncode == 0, stderr
    return stderr


@pytest.mark.skipif(os.name != "posix", reason="POSIX fork and inherited pipe readers")
def test_startup_failure_returns_while_descendant_holds_response_reader(tmp_path: Path) -> None:
    _run_round_driver(tmp_path, """\
        import os
        import select
        import sys
        from pathlib import Path

        import numpy as np

        from fedference.federation import run_multiprocess_round
        from fedference.federation.process import _worker_round

        worker_pid = Path(__file__).with_name("worker_pid")
        release_fifo = Path(__file__).with_name("descendant_release")

        def fork_before_readiness(frame, event, _arg):
            if event != "call" or frame.f_code is not _worker_round.__code__:
                return
            sys.setprofile(None)
            response = frame.f_locals["response_queue"]._reader.fileno()
            release = os.open(release_fifo, os.O_RDONLY)
            if os.fork() != 0:
                worker_pid.write_text(str(os.getpid()))
                os._exit(17)
            # Hold only the response reader and the test's release reader. In
            # particular, do not keep the worker's exit sentinel open.
            first, second = sorted((response, release))
            os.closerange(0, first)
            os.closerange(first + 1, second)
            os.closerange(second + 1, os.sysconf("SC_OPEN_MAX"))
            # Bound the hold even if a response feeder blocks teardown. Close
            # the FIFO first so a late driver cannot mistake EOF for success.
            try:
                select.select([release], [], [], 6.0)
            finally:
                os.close(release)
                os._exit(0)

        if __name__ == "__mp_main__":
            sys.setprofile(fork_before_readiness)
        elif __name__ == "__main__":
            os.mkfifo(release_fifo)
            reader = os.open(release_fifo, os.O_RDONLY | os.O_NONBLOCK)
            try:
                release = os.open(release_fifo, os.O_WRONLY | os.O_NONBLOCK)
            finally:
                os.close(reader)
            try:
                # This belief would fill the response pipe if staged on its queue.
                belief = np.full(2**18, 2.0**-18)
                try:
                    run_multiprocess_round([belief], timeout=0.25, startup_timeout=5.0)
                except TimeoutError as exc:
                    assert "worker startup" in str(exc), exc
                else:
                    raise AssertionError("worker exited before readiness")
                try:
                    os.waitpid(int(worker_pid.read_text()), os.WNOHANG)
                except ChildProcessError:
                    pass
                else:
                    raise AssertionError("the federation worker was not reaped")
                # With no other FIFO reader, this succeeds only while the
                # descendant still holds the response reader.
                assert os.write(release, b"1") == 1
            finally:
                os.close(release)
        """)


@pytest.mark.skipif(os.name != "posix", reason="POSIX file descriptor limits")
@pytest.mark.parametrize("stage", ["queue", "release-pipe"])
def test_partial_round_allocation_releases_descriptors_with_live_error(tmp_path: Path, stage: str) -> None:
    _run_round_driver(tmp_path, """\
        import errno
        import os
        import resource
        import sys
        import threading
        from contextlib import ExitStack
        from multiprocessing import resource_tracker
        from multiprocessing.context import BaseContext
        from traceback import walk_tb

        import numpy as np

        from fedference.federation import run_multiprocess_round
        from fedference.federation.process import _run_process_round

        stage = sys.argv[1]
        target = BaseContext.BoundedSemaphore if stage == "queue" else BaseContext.Pipe
        attempts = 0
        limit = resource.RLIMIT_NOFILE
        limits = resource.getrlimit(limit)

        def exhaust_at_stage(frame, event, _arg):
            global attempts
            if event != "call" or frame.f_code is not target.__code__:
                return
            if stage == "release-pipe" and frame.f_back.f_code is not _run_process_round.__code__:
                return
            attempts += 1
            if attempts == 2:
                # Fail the real allocation after one complete queue plus the
                # second queue's pipe and locks, or after the first release pipe.
                resource.setrlimit(limit, (0, limits[1]))
                sys.setprofile(None)

        def probe_slots():
            with ExitStack() as descriptors:
                fds = []
                for _ in range(32):
                    fd = os.open(os.devnull, os.O_RDONLY)
                    descriptors.callback(os.close, fd)
                    fds.append(fd)
                return fds

        resource_tracker.ensure_running()
        belief = np.array([0.25, 0.75])
        before = probe_slots()
        # Keep allocations within the probed range, including macOS semaphores.
        probe_limit = (before[-1] + 1, limits[1])
        resource.setrlimit(limit, probe_limit)
        threading.setprofile(exhaust_at_stage)
        try:
            run_multiprocess_round([belief, belief])
        except OSError as exc:
            assert exc.errno == errno.EMFILE, exc
            assert attempts == 2
            assert any(frame.f_code is target.__code__ for frame, _ in walk_tb(exc.__traceback__))
            resource.setrlimit(limit, probe_limit)
            # Keep the full exception traceback live during the descriptor probe.
            assert probe_slots() == before
        else:
            raise AssertionError("resource pressure should prevent the round from starting")
        finally:
            threading.setprofile(None)
            resource.setrlimit(limit, limits)
        """, stage)


@pytest.mark.skipif(os.name != "posix", reason="POSIX caller interrupt and descriptor probe")
@pytest.mark.parametrize("failure", ["interrupt", "shutdown"])
def test_owner_not_launched_leaves_no_cancellation_descriptors(tmp_path: Path, failure: str) -> None:
    stderr = _run_round_driver(tmp_path, """\
        import atexit
        import os
        import signal
        import sys
        from pathlib import Path
        from threading import Thread

        import numpy as np

        from fedference.federation import run_multiprocess_round

        failure = sys.argv[1]

        def probe_pipe():
            reader, writer = os.pipe()
            os.close(reader)
            os.close(writer)
            return reader, writer

        def interrupt_launch(frame, event, _arg):
            if event == "call" and frame.f_code is Thread.start.__code__:
                sys.setprofile(None)
                signal.raise_signal(signal.SIGINT)

        marker = Path(__file__).with_name("descriptors_released")

        def check_refusal():
            before = probe_pipe()
            if failure == "interrupt":
                sys.setprofile(interrupt_launch)
            try:
                run_multiprocess_round([np.array([0.25, 0.75])])
            except KeyboardInterrupt:
                assert failure == "interrupt"
                assert probe_pipe() == before
            except RuntimeError as exc:
                assert failure == "shutdown" and "interpreter shutdown" in str(exc), exc
                assert probe_pipe() == before
            else:
                raise AssertionError("round launched despite the owner startup failure")
            finally:
                sys.setprofile(None)
            # atexit prints uncaught exceptions without failing the subprocess.
            marker.touch()

        if __name__ == "__main__":
            if failure == "shutdown":
                atexit.register(check_refusal)
            else:
                check_refusal()
        """, failure)
    assert (tmp_path / "descriptors_released").is_file(), stderr


@pytest.mark.skipif(os.name != "posix", reason="POSIX queue frames use byte-stream pipes")
@pytest.mark.parametrize(("frame_number", "failure"), [(1, "timeout"), (2, "timeout"), (1, "interrupt")])
def test_partial_worker_frame_aborts_and_full_frame_succeeds_on_retry(
    tmp_path: Path, frame_number: int, failure: str,
) -> None:
    _run_round_driver(tmp_path, """\
        import os
        import signal
        import sys
        import threading
        from multiprocessing import active_children
        from multiprocessing.connection import Connection
        from pathlib import Path

        import numpy as np

        from fedference.aggregation import robust_aggregate
        from fedference.federation import run_multiprocess_round

        frame_number, failure = int(sys.argv[1]), sys.argv[2]
        partial = Path(__file__).with_name("partial_frame")
        large_frames = 0

        def truncate_feeder(frame, event, _arg):
            global large_frames
            if event != "call" or frame.f_code is not Connection._send.__code__:
                return
            caller = frame.f_back
            if caller.f_code is not Connection._send_bytes.__code__ or len(caller.f_locals["buf"]) <= 16384:
                return
            if len(frame.f_locals["buf"]) == 4:
                large_frames += 1
                if large_frames == frame_number:
                    partial.touch()
            elif large_frames == frame_number:
                # Queue's feeder sent the length, but no reader can get the payload.
                os._exit(17)

        if __name__ == "__mp_main__" and not partial.exists():
            threading.setprofile(truncate_feeder)
        elif __name__ == "__main__":
            belief = np.full(2**14, 2.0**-14)
            caller = threading.get_ident()

            def interrupt_payload_read(frame, event, _arg):
                if (event == "call" and frame.f_code is Connection._recv.__code__
                    and frame.f_locals["size"] > 16384):
                    sys.setprofile(None)
                    signal.pthread_kill(caller, signal.SIGINT)

            if failure == "interrupt":
                threading.setprofile(interrupt_payload_read)
            try:
                run_multiprocess_round([belief], timeout=0.5, startup_timeout=5.0)
            except KeyboardInterrupt:
                assert failure == "interrupt"
            except TimeoutError as exc:
                assert failure == "timeout" and "federation round timed out" in str(exc), exc
            else:
                raise AssertionError("accepted an incomplete worker frame")
            finally:
                threading.setprofile(None)
            assert partial.is_file()
            assert not active_children()
            result = run_multiprocess_round([belief], timeout=2.0, startup_timeout=5.0)
            np.testing.assert_array_equal(
                result, robust_aggregate([belief], robustness=0.0).consensus,
            )
        """, str(frame_number), failure)


@pytest.mark.skipif(os.name != "posix", reason="POSIX spawn bootstrap and caller signals")
@pytest.mark.parametrize("failure", ["deadline", "sigint", "sigalrm"])
def test_stalled_spawn_bootstrap_reaps_native_child_before_return(
    tmp_path: Path, failure: str,
) -> None:
    _run_round_driver(tmp_path, """\
        import os
        import signal
        import sys
        from pathlib import Path
        from threading import Thread, get_ident

        failure = sys.argv[1]
        pid_file = Path(__file__).with_name("importing_pid")
        notification = Path(__file__).with_name("importing_fifo")

        if __name__ == "__mp_main__" and not pid_file.exists():
            # Preparation was unpickled; do not let the child read its process pickle.
            signal.signal(signal.SIGTERM, signal.SIG_IGN)
            pid_file.write_text(str(os.getpid()))
            if failure != "deadline":
                with notification.open("wb") as ready:
                    ready.write(b"1")
            signal.pause()
            os._exit(17)
        elif __name__ == "__main__":
            import numpy as np

            from fedference.aggregation import robust_aggregate
            from fedference.federation import run_multiprocess_round

            def alarm(_signal, _frame):
                raise TimeoutError("caller alarm")

            if failure != "deadline":
                caller = get_ident()
                signum = {"sigint": signal.SIGINT, "sigalrm": signal.SIGALRM}[failure]
                if failure == "sigalrm":
                    signal.signal(signum, alarm)
                os.mkfifo(notification)

                def interrupt_caller():
                    with notification.open("rb") as ready:
                        if ready.read(1):
                            signal.pthread_kill(caller, signum)

                Thread(target=interrupt_caller, daemon=True).start()

            # The process pickle cannot fit in the pipe while the child imports.
            large_belief = np.full(2**18, 2.0**-18)
            try:
                run_multiprocess_round(
                    [large_belief], timeout=0.5,
                    startup_timeout=2.0 if failure == "deadline" else 30.0,
                )
            except KeyboardInterrupt:
                assert failure == "sigint"
            except TimeoutError as exc:
                expected = {"deadline": "worker startup", "sigalrm": "caller alarm"}
                assert expected[failure] in str(exc), exc
            else:
                raise AssertionError("returned consensus before the worker imported")
            try:
                os.waitpid(int(pid_file.read_text()), os.WNOHANG)
            except ChildProcessError:
                pass
            else:
                raise AssertionError("caller regained control before the native child was reaped")
            belief = np.array([0.25, 0.75])
            np.testing.assert_array_equal(
                run_multiprocess_round([belief], timeout=2.0, startup_timeout=5.0),
                robust_aggregate([belief], robustness=0.0).consensus,
            )
        """, failure)


@pytest.mark.skipif(sys.platform != "win32", reason="Windows overlapped bootstrap pipe")
@pytest.mark.parametrize("failure", ["deadline", "interrupt"])
def test_windows_stalled_bootstrap_aborts_during_import(tmp_path: Path, failure: str) -> None:
    _run_round_driver(tmp_path, """\
        import os
        import signal
        import sys
        from concurrent.futures import Future
        from multiprocessing import active_children
        from pathlib import Path
        from time import sleep

        root = Path(__file__).parent
        importing = root / "importing"
        finished = root / "import_finished"
        open_in_worker = root / "open_in_worker"

        if __name__ == "__mp_main__" and not importing.exists():
            with open_in_worker.open("wb"):
                importing.touch()
                sleep(8.0)
                finished.touch()
            os._exit(17)
        elif __name__ == "__main__":
            import numpy as np

            from fedference.aggregation import robust_aggregate
            from fedference.federation import run_multiprocess_round
            from fedference.federation.process import _run_owned

            failure = sys.argv[1]

            def interrupt_bootstrap(frame, event, _arg):
                if (event == "call" and frame.f_code is Future.result.__code__
                    and frame.f_back.f_code is _run_owned.__code__):
                    sys.setprofile(None)
                    while not importing.exists():
                        sleep(0.01)
                    signal.raise_signal(signal.SIGINT)

            large_belief = np.full(2**18, 2.0**-18)
            if failure == "interrupt":
                sys.setprofile(interrupt_bootstrap)
            try:
                run_multiprocess_round(
                    [large_belief], timeout=0.5, startup_timeout=4.0 if failure == "deadline" else 30.0,
                )
            except KeyboardInterrupt:
                assert failure == "interrupt"
            except TimeoutError as exc:
                assert failure == "deadline" and "worker startup" in str(exc), exc
            else:
                raise AssertionError("returned consensus before the worker imported")
            finally:
                sys.setprofile(None)
            assert importing.is_file() and not finished.exists()
            # Windows cannot unlink this file while the stalled child holds it open.
            open_in_worker.unlink()
            assert not active_children()
            belief = np.array([0.25, 0.75])
            np.testing.assert_array_equal(
                run_multiprocess_round([belief], timeout=2.0, startup_timeout=5.0),
                robust_aggregate([belief], robustness=0.0).consensus,
            )
        """, failure)


@pytest.mark.skipif(os.name != "posix", reason="POSIX application exit and caller signals")
@pytest.mark.parametrize("repeat_interrupt", [False, True])
def test_interrupt_during_graceful_exit_terminates_and_reaps_worker(
    tmp_path: Path, repeat_interrupt: bool,
) -> None:
    _run_round_driver(tmp_path, """\
        import atexit
        import os
        import signal
        import sys
        import threading
        from multiprocessing import resource_tracker
        from multiprocessing.connection import Connection, _ConnectionBase
        from pathlib import Path

        root = Path(__file__).parent
        notification = root / "worker_exiting"
        pid_file = root / "worker_pid"

        def stall_in_exit_handler():
            signal.signal(signal.SIGTERM, signal.SIG_IGN)
            pid_file.write_text(str(os.getpid()))
            with notification.open("wb") as ready:
                ready.write(b"1")
            signal.pause()

        if __name__ == "__mp_main__":
            atexit.register(stall_in_exit_handler)
        elif __name__ == "__main__":
            import numpy as np

            from fedference.federation import run_multiprocess_round
            from fedference.federation.process import _stop_processes

            repeat_interrupt = sys.argv[1] == "True"
            repeated = False
            joining = threading.Event()
            caller = threading.get_ident()

            def probe_pipes():
                fds = (*os.pipe(), *os.pipe())
                for fd in fds:
                    os.close(fd)
                return fds

            def on_teardown(frame, event, _arg):
                if (event == "call" and frame.f_code is _stop_processes.__code__
                    and frame.f_locals["graceful"]):
                    sys.setprofile(None)
                    joining.set()

            def interrupt_notification(frame, event, function):
                global repeated
                if event != "c_call":
                    return
                close = function is os.close and frame.f_code is _ConnectionBase.close.__code__
                write = function is os.write and frame.f_code is Connection._send.__code__
                if close or write:
                    # Interrupt just before the native cancellation operation.
                    sys.setprofile(None)
                    repeated = True
                    signal.raise_signal(signal.SIGINT)

            def interrupt_caller(_signal, _frame):
                if repeat_interrupt:
                    sys.setprofile(interrupt_notification)
                raise KeyboardInterrupt("caller interrupted")

            def interrupt_when_exiting():
                with notification.open("rb") as ready:
                    assert ready.read(1) == b"1"
                joining.wait()
                signal.pthread_kill(caller, signal.SIGALRM)

            os.mkfifo(notification)
            signal.signal(signal.SIGALRM, interrupt_caller)
            resource_tracker.ensure_running()
            before = probe_pipes()
            threading.Thread(target=interrupt_when_exiting, daemon=True).start()
            threading.setprofile(on_teardown)
            try:
                run_multiprocess_round([np.array([0.25, 0.75])], timeout=30.0, startup_timeout=5.0)
            except KeyboardInterrupt as exc:
                assert str(exc) == "caller interrupted", exc
            else:
                raise AssertionError("worker exited despite its stalled application handler")
            finally:
                threading.setprofile(None)
                sys.setprofile(None)
            assert repeated == repeat_interrupt
            assert probe_pipes() == before
            try:
                os.waitpid(int(pid_file.read_text()), os.WNOHANG)
            except ChildProcessError:
                pass
            else:
                raise AssertionError("caller regained control before the native child was reaped")
        """, str(repeat_interrupt))


def _interrupt_during_real_reap() -> None:
    from fedference.federation.process import _RoundProcess, _finish_round, _run_owned

    exit_codes: list[int | None] = []

    def owned_round(cancelled: _ConnectionBase) -> None:
        worker = _RoundProcess(target=os._exit, args=(17,))
        worker.start()

        def after_waitpid(_frame: FrameType, event: str, function: Any) -> None:
            if event == "c_return" and function is os.waitpid:
                # This is after the native status was consumed but before
                # multiprocessing can cache it. Schedule the caller interrupt.
                sys.setprofile(None)
                interrupt_main()

        try:
            worker.send_bootstrap(cancelled, monotonic() + 5.0)
            assert wait([worker.sentinel], timeout=5.0)
        finally:
            if os.name == "posix":
                sys.setprofile(after_waitpid)
            else:
                interrupt_main()
            try:
                exit_codes.extend(_finish_round((), [worker], 0.25, (), graceful=True, cancelled=cancelled))
            finally:
                sys.setprofile(None)

    with pytest.raises(KeyboardInterrupt):
        _run_owned(owned_round)
    assert exit_codes == [17]
    assert not active_children()


def test_caller_interrupt_does_not_lose_native_exit_status() -> None:
    # Isolate the interpreter interrupt from the pytest runner and bound the run.
    driver = get_context("spawn").Process(target=_interrupt_during_real_reap)
    driver.start()
    try:
        driver.join(timeout=12.0)
        assert driver.exitcode == 0
    finally:
        if driver.is_alive():
            driver.kill()
            driver.join(timeout=5.0)
        driver.close()
