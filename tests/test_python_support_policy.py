"""Python 3.11 support decision and Dependabot compatibility settings (#108)."""

from __future__ import annotations

import tomllib
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]


def test_python_311_floor_is_declared_and_tested() -> None:
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert project["project"]["requires-python"] == ">=3.11"
    classifiers = project["project"]["classifiers"]
    assert "Programming Language :: Python :: 3.11" in classifiers
    assert "Programming Language :: Python :: 3.12" in classifiers
    assert "Programming Language :: Python :: 3.13" in classifiers
    workflow = yaml.safe_load((ROOT / ".github/workflows/ci.yml").read_text(encoding="utf-8"))
    matrix = workflow["jobs"]["compatibility"]["strategy"]["matrix"]["python-version"]
    assert "3.11" in matrix and "3.13" in matrix
    assert workflow["jobs"]["gate"]["needs"] == [
        "fast-checks",
        "test-shards",
        "gnn-shard",
        "compatibility",
    ]
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    assert "Python support and dependency updates" in readme
    assert "The workflow tests 3.11, 3.12 and 3.13" in readme


def test_dependabot_skips_versions_that_drop_python_311() -> None:
    config = yaml.safe_load((ROOT / ".github/dependabot.yml").read_text(encoding="utf-8"))
    update = next(row for row in config["updates"] if row["package-ecosystem"] == "uv")
    ignores = update["ignore"]
    assert {"dependency-name": "numpy", "versions": [">=2.5.5"]} in ignores
    assert {"dependency-name": "scipy", "versions": [">=1.18.1"]} in ignores
    lock = (ROOT / "uv.lock").read_text(encoding="utf-8")
    # The lock keeps both resolution profiles rather than dropping Python 3.11.
    assert 'requires-python = ">=3.11"' in lock
    assert "python_full_version < '3.12'" in lock
    assert 'name = "numpy"' in lock and 'version = "2.5.5"' in lock
    assert 'name = "scipy"' in lock and 'version = "1.18.1"' in lock
