"""Tests for the complexity-scaling figure generator."""

from __future__ import annotations

import json
from itertools import combinations
from pathlib import Path

import pytest
from matplotlib.text import Annotation, Text

from fedference.complexity import ComplexityBenchmarkConfig
from fedference.experiments.complexity import run_complexity_scaling
from figures._common import FIGURE_EXPORT_DPI, MIN_QUANTITATIVE_FONT_SIZE, apply_style, plt, semantic_style
from figures.complexity_scaling import _plot_measurements, generate_complexity_scaling


def _report():
    config = ComplexityBenchmarkConfig(
        agent_sizes=(2, 4, 8),
        state_sizes=(4, 8, 16),
        sharing_agent_sizes=(2, 4, 8),
        modality_sizes=(1, 2, 4),
        fixed_agent_count=4,
        fixed_state_count=8,
        inference_state_count=8,
        observation_count=3,
        repeats=1,
        warmups=0,
        max_iter=2,
        seed=21,
    )
    return run_complexity_scaling(config)


def test_generate_complexity_scaling_writes_png_and_pdf(tmp_path: Path) -> None:
    out = generate_complexity_scaling(_report(), project_root=tmp_path)
    assert out.name == "complexity_scaling.png"
    assert out.read_bytes()[:8] == b"\x89PNG\r\n\x1a\n"
    assert out.with_suffix(".pdf").exists()


def test_generate_complexity_scaling_rejects_missing_measurement(tmp_path: Path) -> None:
    report = _report()
    report["measurements"] = [
        row
        for row in report["measurements"]
        if not (row["method"] == "infer_states" and row["axis"] == "modalities")
    ]
    with pytest.raises(ValueError, match="missing measurement"):
        generate_complexity_scaling(report, project_root=tmp_path)


@pytest.mark.publication
def test_state_scaling_labels_clear_their_neighbours_and_track_the_series() -> None:
    """Check the real publication endpoints on a manuscript-sized log-log panel."""
    path = Path(__file__).resolve().parents[2] / "output/reports/complexity_scaling.json"
    report = json.loads(path.read_text(encoding="utf-8"))
    rows = [row for row in report["measurements"] if row["axis"] == "states"]
    expected = {
        "log_linear_pool": ("log pool", "naive"),
        "robust_aggregate": ("heuristic robust", "heuristic_robust"),
        "variational_aggregate": ("variational", "variational"),
    }
    apply_style()
    fig, ax = plt.subplots(figsize=(4.1, 4.3), dpi=FIGURE_EXPORT_DPI)
    try:
        _plot_measurements(ax, rows, xlabel="Number of states", title="Aggregation scaling with states")
        fig.canvas.draw()
        renderer = fig.canvas.get_renderer()
        labels = {text.get_text(): text for text in ax.texts if isinstance(text, Annotation)}
        assert len(labels) == len(rows) == len(expected)
        bounds = []
        for row in rows:
            text, role = expected[row["method"]]
            label = labels[text]
            assert label.xy == (row["sizes"][-1], row["median_seconds"][-1])
            assert label.get_color() == semantic_style(role).keyline
            assert label.get_fontsize() >= MIN_QUANTITATIVE_FONT_SIZE
            # Measure the lettering itself, excluding the leader back to its data point.
            box = Text.get_window_extent(label, renderer)
            assert ax.bbox.y0 <= box.y0 < box.y1 <= ax.bbox.y1
            x, y = ax.transData.transform(label.xy)
            assert x < box.x0 < box.x1 <= fig.bbox.x1
            if not box.y0 <= y <= box.y1:
                assert label.arrow_patch is not None
            bounds.append((label.xy[1], box))
        for (y1, first), (y2, second) in combinations(bounds, 2):
            assert not first.overlaps(second)
            assert (y2 - y1) * (second.y0 - first.y0) >= 0
    finally:
        plt.close(fig)
