"""Shared real-file fixtures and subprocess drivers for analysis stage tests."""

from __future__ import annotations

import json
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pytest

from analysis.stage_workspace import prepare_workspace
from tests.analysis.test_workflow import _make_project

SOURCE = Path(__file__).resolve().parents[2]
SCRIPT = SOURCE / "scripts/analysis_stages.py"
_CLI_TIMEOUT = 150


#: Make the smoke review grid sleep far longer than any test budget. The real
#: smoke producer finishes in well under a second, so a wall-clock deadline
#: cannot deterministically expire while it runs; a test that needs that expiry
#: freezes a deliberately slow producer into its own admitted source copy.
_STALLED_REVIEW_GRID = """

_original_review_grid_report = _review_grid_report


def _review_grid_report(config, *, smoke=False):
    import time

    time.sleep(3600)
    return _original_review_grid_report(config, smoke=smoke)
"""


def make_prepared_workspace(tmp_path: Path, *, stall_review_grid: bool = False) -> tuple[Path, Path]:
    """Copy the real source into a project and prepare an admitted workspace.

    ``stall_review_grid`` appends a sleeping wrapper to the copied producer
    before the identity is computed, so the frozen-source admission still
    matches and the worker can run it.
    """
    project = tmp_path / "project"
    project.mkdir()
    shutil.copytree(SOURCE / "src", project / "src")
    shutil.copytree(SOURCE / "scripts", project / "scripts")
    for name in ("pyproject.toml", "uv.lock", "experiment_plan.yaml"):
        shutil.copy2(SOURCE / name, project / name)
    if stall_review_grid:
        producer = project / "src/analysis/producers/robustness.py"
        producer.write_text(producer.read_text() + _STALLED_REVIEW_GRID)
    _make_project(project)
    workspace = tmp_path / "workspace"
    prepare_workspace(project, workspace, profile="smoke")
    return project, workspace


@pytest.fixture
def prepared(tmp_path: Path) -> tuple[Path, Path]:
    return make_prepared_workspace(tmp_path)


def cli(
    workspace: Path, *arguments: str, timeout: float = _CLI_TIMEOUT
) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, "-IB", str(SCRIPT), *arguments, "--workspace", str(workspace)]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        stdout, stderr = process.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        process.terminate()
        process.communicate(timeout=10)
        raise
    return subprocess.CompletedProcess(command, process.returncode, stdout, stderr)


def _scaled(seconds: str) -> tuple[str, float]:
    """Return the smoke worker budget and the outer CLI timeout.

    The allowances in these tests are wall-clock smoke bounds, not scientific
    budgets. On a heavily loaded shared host every stage runs near them (issue
    011: robustness_onset, conditional_world and figures each timed out in turn
    at load ~8), so such a host sets e.g. FEDFERENCE_TEST_TIME_SCALE=3. Unset,
    the scale is 1 and the allowances are exactly as written. Only run() is
    scaled; tests that pass --max-seconds themselves to exercise expiry are not.
    """
    raw = os.environ.get("FEDFERENCE_TEST_TIME_SCALE", "1")
    try:
        scale = float(raw)
    except ValueError as exc:
        raise ValueError(f"FEDFERENCE_TEST_TIME_SCALE must be in [1, 10], got {raw!r}") from exc
    if not math.isfinite(scale) or not 1 <= scale <= 10:
        raise ValueError(f"FEDFERENCE_TEST_TIME_SCALE must be in [1, 10], got {raw!r}")
    budget = seconds if scale == 1 else f"{float(seconds) * scale:g}"
    # Reserve the same startup and reporting margin as the unscaled 120s
    # figures run. The parent must not preempt the worker's own deadline.
    return budget, max(_CLI_TIMEOUT, float(budget) + 30)


def run(
    workspace: Path,
    stage: str = "belief_sharing",
    seconds: str = "20",
    max_rss_mb: str | None = None,
) -> dict:
    budget, timeout = _scaled(seconds)
    arguments = ["run", "--stage", stage, "--max-seconds", budget]
    if max_rss_mb is not None:
        arguments += ["--max-rss-mb", max_rss_mb]
    result = cli(workspace, *arguments, timeout=timeout)
    assert result.returncode == 0, (result.stdout, result.stderr)
    return json.loads(result.stdout)


def wait_for(path: Path, process: subprocess.Popen[str]) -> None:
    # A failure-latency bound only: the loop exits as soon as the path appears
    # or the process ends. 15 s was too short for worker start-up under load.
    deadline = time.monotonic() + 60
    while not path.exists() and process.poll() is None and time.monotonic() < deadline:
        time.sleep(0.02)
    assert path.exists(), f"real worker did not reach {path.name}"
