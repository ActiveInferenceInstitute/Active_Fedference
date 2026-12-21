"""Check the current timing evidence independently of the archived serializer witness."""

from __future__ import annotations

import hashlib
import json
import math
import statistics
from pathlib import Path
from typing import Any

import pytest

from analysis.stage_identity import output_baseline
from analysis.workflow import _write_json
from publication.pipeline_freshness import (
    _publication_analysis_execution,
    pipeline_stage_record,
)

_ROOT = Path(__file__).resolve().parents[2]
_REPORT = "output/reports/complexity_scaling.json"
_TIMINGS = {"samples_seconds", "min_seconds", "median_seconds", "max_seconds", "observed_log_log_slope"}
# Canonical SHA-256 of the 34dda0fd fixture after removing only machine and the five measured fields.
_DESIGN = "c4ab54fc31653ac0aec5985f373dc2dae34b8d2705e5f7f8171c31b836c11611"


def _encode(value: object) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def _parse_canonical(raw: bytes) -> dict[str, Any]:
    # Feed the real writer an unsorted mapping at every level, even for a sorted source.
    payload = json.loads(raw, object_pairs_hook=lambda pairs: dict(reversed(pairs)))
    assert _encode(payload) == raw, "canonical timing report bytes"
    return payload


def _check_report_hash(raw: bytes, expected: str) -> None:
    assert hashlib.sha256(raw).hexdigest() == expected, "recorded timing report hash"


def _check_receipt(raw: bytes, stage: dict[str, Any]) -> None:
    hashes = stage["output_hashes"]
    entries = "".join(f"{digest}  {path}\n" for path, digest in sorted(hashes.items()))
    assert stage["stage"] == "analysis"
    assert _REPORT in hashes, "timing report path"
    assert hashlib.sha256(entries.encode("utf-8")).hexdigest() == stage["output_digest"], "analysis map"
    _check_report_hash(raw, hashes[_REPORT])


def _check_measurements(payload: dict[str, Any]) -> None:
    design = {key: value for key, value in payload.items() if key != "machine"}
    design["measurements"] = [
        {key: value for key, value in row.items() if key not in _TIMINGS}
        for row in payload["measurements"]
    ]
    assert hashlib.sha256(_encode(design)).hexdigest() == _DESIGN, "timing design"

    machine = payload["machine"]
    assert set(machine) == {
        "cpu_count", "machine", "numpy", "platform", "python", "python_implementation",
        "sys_executable", "system", "timer",
    }
    assert type(machine["cpu_count"]) is int and machine["cpu_count"] > 0, "CPU count"
    for key in machine.keys() - {"cpu_count"}:
        assert isinstance(machine[key], str) and machine[key].strip(), f"machine field {key}"
    assert machine["timer"] == "time.perf_counter"
    assert "/" not in machine["sys_executable"] and "\\" not in machine["sys_executable"]

    for row in payload["measurements"]:
        samples = row["samples_seconds"]
        assert isinstance(samples, list) and len(samples) == len(row["sizes"]), "sample grid"
        for group in samples:
            assert isinstance(group, list) and len(group) == row["repeats"], "repeat count"
            assert all(type(t) is float and math.isfinite(t) and t > 0 for t in group), "duration"
        for key, expected in (
            ("min_seconds", [min(group) for group in samples]),
            ("median_seconds", [statistics.median(group) for group in samples]),
            ("max_seconds", [max(group) for group in samples]),
        ):
            assert row[key] == expected and all(type(t) is float for t in row[key]), key
        # The producer uses NumPy polyfit. Refit independently from the verified medians.
        regression = statistics.linear_regression(
            [math.log(size) for size in row["sizes"]],
            [math.log(t) for t in row["median_seconds"]],
        )
        slope = row["observed_log_log_slope"]
        assert type(slope) is float and math.isclose(
            regression.slope, slope, rel_tol=1e-10, abs_tol=1e-11
        ), "observed timing slope"


def test_current_complexity_report_matches_record_and_writer(tmp_path: Path) -> None:
    source = _ROOT / _REPORT
    raw = source.read_bytes()
    stage = pipeline_stage_record(_ROOT, "analysis")
    _check_receipt(raw, stage)
    # Bind the recorded producer and every output, even for an archive with older source inputs.
    assert stage["output_hashes"] == output_baseline(_ROOT)
    execution = _publication_analysis_execution(_ROOT)
    assert stage["analysis_execution"] == execution
    assert execution["analysis_input_snapshot"] == {
        "input_digest": stage["input_digest"],
        "input_hashes": stage["input_hashes"],
    }
    payload = _parse_canonical(raw)
    _check_measurements(payload)
    expected = _encode(payload)

    destination = tmp_path / "complexity_scaling.json"
    _write_json(payload, destination, schema="complexity_scaling")

    assert destination.read_bytes() == expected == raw
    assert source.read_bytes() == raw


def test_timing_report_rejects_noncanonical_order() -> None:
    payload = _parse_canonical((_ROOT / _REPORT).read_bytes())
    unsorted = (json.dumps(payload, indent=2, allow_nan=False) + "\n").encode("utf-8")
    with pytest.raises(AssertionError, match="canonical timing report bytes"):
        _parse_canonical(unsorted)


def test_analysis_map_and_unsummarized_samples_are_bound() -> None:
    raw = (_ROOT / _REPORT).read_bytes()
    stage = pipeline_stage_record(_ROOT, "analysis")
    _check_receipt(raw, stage)
    with pytest.raises(AssertionError, match="analysis map"):
        _check_receipt(raw, {**stage, "output_digest": "0" * 64})

    wrong_path = dict(stage["output_hashes"])
    wrong_path["output/reports/other.json"] = wrong_path.pop(_REPORT)
    with pytest.raises(AssertionError, match="timing report path"):
        _check_receipt(raw, {**stage, "output_hashes": wrong_path})

    # Even a valid run with tied timings must reject a one-ULP edit to any sample.
    live = _parse_canonical(raw)
    sample = live["measurements"][0]["samples_seconds"][0]
    sample[0] = math.nextafter(sample[0], 1.0 if sample[0] != 1.0 else 0.0)
    with pytest.raises(AssertionError, match="recorded timing report hash"):
        _check_receipt(_encode(live), stage)

    # The archive has a known interior sample. Its one-ULP edit preserves all summaries.
    fixture = _ROOT / "tests/fixtures/analysis/complexity_scaling-34dda0fd.json"
    archived = fixture.read_bytes()
    pinned = "f1a03bc23c6d430b13b860bcd0b5f2e7672af4b6074317ed876d183c34f66038"
    _check_report_hash(archived, pinned)
    payload = _parse_canonical(archived)
    group = payload["measurements"][0]["samples_seconds"][0]
    assert sorted(group)[0] < group[3] < sorted(group)[2]
    group[3] = math.nextafter(group[3], math.inf)
    _check_measurements(payload)
    with pytest.raises(AssertionError, match="recorded timing report hash"):
        _check_report_hash(_encode(payload), pinned)
    assert fixture.read_bytes() == archived


@pytest.mark.parametrize(
    ("field", "reason"),
    [
        ("seed", "timing design"),
        ("work_units", "timing design"),
        ("input_digests", "timing design"),
        ("row_order", "timing design"),
        ("grid", "sample grid"),
        ("repeats", "repeat count"),
        ("zero", "duration"),
        ("negative", "duration"),
        ("nonfinite", "duration"),
        ("min_seconds", "min_seconds"),
        ("median_seconds", "median_seconds"),
        ("max_seconds", "max_seconds"),
        ("observed_log_log_slope", "observed timing slope"),
    ],
)
def test_timing_report_rejects_inconsistent_measurements(field: str, reason: str) -> None:
    payload = _parse_canonical((_ROOT / _REPORT).read_bytes())
    row = payload["measurements"][0]
    if field == "seed":
        payload["seed"] += 1
    elif field == "input_digests":
        row[field][0] = "0" * 64
    elif field == "row_order":
        payload["measurements"].reverse()
    elif field == "grid":
        row["samples_seconds"].pop()
    elif field == "repeats":
        row["samples_seconds"][0].pop()
    elif field in {"zero", "negative", "nonfinite"}:
        row["samples_seconds"][0][0] = {"zero": 0.0, "negative": -1.0, "nonfinite": math.inf}[field]
    elif field == "observed_log_log_slope":
        row[field] += 1.0
    else:
        row[field][0] += 1
    with pytest.raises(AssertionError, match=reason):
        _check_measurements(payload)
