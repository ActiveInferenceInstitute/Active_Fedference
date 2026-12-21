"""End-to-end federation transport tests.

Uses threading-safe ``queue.Queue`` and a single-machine OS-process helper to
exercise the worker -> server -> worker round trip and assert bit-identity to
the in-process ``robust_aggregate`` call. The bit-identity rests on the lossless
float64 serialization in :mod:`fedference.federation.transport`.
"""

from __future__ import annotations

import queue
import subprocess
import sys
from pathlib import Path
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
        run_multiprocess_round([np.asarray([0.5, 0.5])], timeout=1.0, startup_timeout=True)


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
    from multiprocessing import get_context

    from fedference.federation.process import _worker_round

    context = get_context("spawn")
    requests, responses, results, ready = (context.Queue() for _ in range(4))
    start = context.Barrier(2)
    belief = np.array([0.25, 0.75])
    worker = context.Process(
        target=_worker_round,
        args=(0, belief, requests, responses, results, ready, start, 20.0, 5.0),
    )
    worker.start()
    try:
        assert ready.get(timeout=20.0) == 0
        with pytest.raises(queue.Empty):
            requests.get(timeout=0.2)
        if admit:
            server = FederationServer(n_workers=1, robustness=0.0)
            start.wait(timeout=5.0)
            expected = server.run_round_result(requests, {0: responses}, timeout=5.0)
            worker_id, consensus = results.get(timeout=5.0)
            assert worker_id == 0
            np.testing.assert_array_equal(consensus, expected.consensus)
        else:
            start.abort()
        worker.join(timeout=5.0)
        assert worker.exitcode == 0
        for channel in (requests, results):
            with pytest.raises(queue.Empty):
                channel.get_nowait()
    finally:
        if worker.is_alive():
            worker.terminate()
            worker.join(timeout=5.0)
        for channel in (requests, responses, results, ready):
            channel.close()
            channel.join_thread()


def test_expired_startup_aborts_without_a_partial_round() -> None:
    from multiprocessing import active_children

    before = {child.pid for child in active_children()}
    with pytest.raises(TimeoutError, match="worker startup"):
        run_multiprocess_round([np.array([0.25, 0.75])], timeout=5.0, startup_timeout=1e-9)
    assert {child.pid for child in active_children()} <= before


@pytest.mark.parametrize("admit", [False, True])
def test_worker_transport_preserves_raw_masses_only_after_admission(admit: bool) -> None:
    """Inspect the actual wire payload at both sides of the startup boundary."""
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier

    from fedference.federation.process import _worker_round

    requests, responses, results, ready = (queue.Queue() for _ in range(4))
    start = Barrier(2)
    belief = np.array([0.0, 2.5, 0.0, 7.5])[1::2]
    with ThreadPoolExecutor(max_workers=1) as executor:
        worker = executor.submit(
            _worker_round, 0, belief, requests, responses, results, ready, start, 5.0, 5.0
        )
        assert ready.get(timeout=5) == 0 and requests.empty()
        if admit:
            start.wait(timeout=5)
            worker_id, wire = requests.get(timeout=5)
            assert worker_id == 0 and wire == serialize_belief(belief)
            assert deserialize_belief(wire).tobytes() == belief.tobytes()
            requests.put((worker_id, wire))
            server = FederationServer(n_workers=1, robustness=0.0)
            expected = server.run_round_result(requests, {0: responses}, timeout=5)
            number, received = results.get(timeout=5)
            assert number == 0 and received.tobytes() == expected.consensus.tobytes()
        else:
            start.abort()
        worker.result(timeout=5)
        assert all(channel.empty() for channel in (requests, responses, results, ready))


def test_multiprocess_rejects_incomplete_inputs_and_inconsistent_results() -> None:
    """A missing input or a partial result cannot represent a completed round."""
    from dataclasses import replace

    from fedference import AggregationConfig, aggregate_result
    from fedference.federation import MultiprocessRoundResult, run_multiprocess_round_result

    beliefs = [np.array([0.25, 0.75])]
    config = AggregationConfig(method="robust", robustness=0.0)
    with pytest.raises(TypeError, match="local_posteriors is required"):
        run_multiprocess_round_result()
    with pytest.raises(ValueError, match="mutually exclusive"):
        run_multiprocess_round_result(beliefs, robustness=0.0, config=config)
    direct = aggregate_result(beliefs, config=config)
    complete = MultiprocessRoundResult(direct, (direct.consensus,), config, 1, True)
    with pytest.raises(ValueError, match="one result per worker"):
        replace(complete, n_workers=2)
    with pytest.raises(ValueError, match="finite vectors"):
        replace(complete, worker_consensuses=(np.array([np.nan]),))
    with pytest.raises(ValueError, match="boolean"):
        replace(complete, bit_identical=1)
    with pytest.raises(ValueError, match="AggregationConfig"):
        replace(complete, config={})


@pytest.mark.parametrize("bad", [False, -1, 2, "1", 1.0, 0, np.int64(0)])
def test_readiness_rejects_foreign_and_repeated_ids(bad: object) -> None:
    from time import monotonic

    from fedference.federation.process import _wait_for_readiness

    ready: queue.Queue[object] = queue.Queue()
    ready.put(0)
    ready.put(bad)
    with pytest.raises(RuntimeError, match="announced (an invalid|duplicate) id"):
        _wait_for_readiness(ready, 2, monotonic() + 1.0)


def test_readiness_requires_the_full_set_before_the_deadline() -> None:
    from time import monotonic

    from fedference.federation.process import _wait_for_readiness

    ready: queue.Queue[int] = queue.Queue()
    ready.put(1)
    with pytest.raises(queue.Empty):
        _wait_for_readiness(ready, 2, monotonic() + 0.05)
    ready.put(1)
    ready.put(0)
    with pytest.raises(TimeoutError, match="worker startup"):
        _wait_for_readiness(ready, 2, monotonic())
    _wait_for_readiness(ready, 2, monotonic() + 1.0)
    assert ready.empty()


def _wait_with_ignored_term(ready: Any) -> None:
    import signal
    import time

    signal.signal(signal.SIGTERM, signal.SIG_IGN)
    ready.set()
    time.sleep(30)


def test_failure_reaps_a_worker_that_ignores_termination() -> None:
    """Reap the owned child even when no graceful shutdown time remains."""
    from multiprocessing import get_context

    from fedference.federation.process import _stop_processes

    context = get_context("spawn")
    ready = context.Event()
    child = context.Process(target=_wait_with_ignored_term, args=(ready,))
    child.start()
    try:
        assert ready.wait(timeout=20)
        _stop_processes([child], timeout=0.0)
        assert not child.is_alive() and child.exitcode not in (None, 0)
    finally:
        if child.is_alive():
            child.kill()
        child.join(timeout=5)


@pytest.mark.parametrize("case", ["complete", "partial", "large", "transport", "unread"])
def test_delayed_sibling_respects_both_budgets(tmp_path: Path, case: str) -> None:
    """Delay only a real second spawn and inspect the public helper at return."""
    script = tmp_path / "delayed_sibling.py"
    script.write_text(
        """
import multiprocessing as mp
from pathlib import Path
import sys
import threading
import time

sys.path.insert(0, sys.argv[1])
case = sys.argv[2]
if __name__ == "__mp_main__" and mp.current_process().name.endswith("-2"):
    time.sleep(6.0 if case == "large" else 2.0)
    Path("sibling-imported").touch()

if __name__ == "__main__":
    import numpy as np
    from fedference.aggregation import log_linear_pool
    from fedference.federation.process import run_multiprocess_round_result

    beliefs = [np.array([0.25, 0.75]), np.array([0.8, 0.2])]
    if case == "large":
        # More than a bootstrap pipe's capacity, with no need for numerical work.
        beliefs = [np.full(131072, 1 / 131072) for _ in range(2)]
    if case == "unread":
        # Stall the actual server until workers have stopped waiting for replies.
        # An undeliverable response can exceed the pipe's capacity.
        beliefs = [np.full(32768, 1 / 32768) for _ in range(2)]
        def delay_server(frame, event, arg):
            if event == "call" and frame.f_code.co_name == "run_round_result":
                sys.setprofile(None)
                time.sleep(2.0)
        sys.setprofile(delay_server)
    before = set(threading.enumerate())
    partial = case in ("partial", "large")
    try:
        result = run_multiprocess_round_result(
            beliefs, robustness=0.0, timeout=1e-9 if case == "transport" else 0.75,
            startup_timeout=0.5 if partial else 20.0,
        )
    except TimeoutError as exc:
        assert case != "complete"
        assert ("worker startup" if partial else "round timed out") in str(exc)
        if case == "large":
            assert not Path("sibling-imported").exists(), "launch blocked waiting for the sibling import"
    else:
        assert case == "complete" and Path("sibling-imported").exists()
        expected = log_linear_pool(beliefs).tobytes()
        assert result.bit_identical and len(result.worker_consensuses) == 2
        assert all(item.tobytes() == expected for item in [result.consensus, *result.worker_consensuses])
    assert not mp.active_children(), "surviving workers at return"
    for thread in set(threading.enumerate()) - before:
        if thread.name == "QueueFeederThread":
            thread.join(timeout=2.0)
            assert not thread.is_alive(), "unread response left a blocked queue feeder"
""",
        encoding="utf-8",
    )
    done = subprocess.run(
        [sys.executable, "-IB", str(script), str(Path(__file__).resolve().parents[2] / "src"), case],
        capture_output=True,
        text=True,
        timeout=45,
        cwd=tmp_path,
    )
    assert done.returncode == 0, (done.stdout, done.stderr)
