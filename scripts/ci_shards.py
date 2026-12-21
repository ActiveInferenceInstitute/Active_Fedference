#!/usr/bin/env python3
"""Plan, execute and verify complete module-preserving CI test partitions.

Scheduling weights affect placement only. Every invocation collects the current
suite, and verification rejects missing, duplicated or foreign test results.
Scientific computation and assertions remain owned by the unchanged tests.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import subprocess
import sys
import xml.etree.ElementTree as element_tree
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.validation_profiles import node_profile


def digest(value: Any) -> str:
    """Hash a canonical JSON value for cross-job binding."""
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def checkout_digest() -> str:
    """Bind declared validation inputs, including a dirty local candidate."""
    # Do not import src/ before pytest-cov starts in the test process: doing so
    # would make import-time statements disappear from measured coverage.
    command = [sys.executable, "-c",
               "import sys,json; from pathlib import Path; sys.path.insert(0,sys.argv[1]); "
               "from publication.validation_receipt import validation_input_hashes; "
               "print(json.dumps(validation_input_hashes(Path.cwd())))",
               str(Path(__file__).resolve().parents[1] / "src")]
    return digest(json.loads(subprocess.check_output(command, text=True)))


def partition(nodes: list[str], weights: dict[str, float], count: int) -> list[list[str]]:
    """Greedily balance whole modules; never split a fixture's module."""
    if len(nodes) != len(set(nodes)) or not nodes or count < 1:
        raise ValueError("Expected nonempty unique test IDs and a positive shard count")
    modules: dict[str, list[str]] = {}
    for node in nodes:
        modules.setdefault(node.split("::", 1)[0], []).append(node)
    if count > len(modules):
        raise ValueError("More shards than test modules")
    costs = {module: float(weights.get(module, len(items))) for module, items in modules.items()}
    if any(not math.isfinite(value) or value < 0 for value in costs.values()):
        raise ValueError("Scheduling costs must be finite and nonnegative")
    groups: list[list[str]] = [[] for _ in range(count)]
    loads = [0.0] * count
    for module in sorted(modules, key=lambda name: (-costs[name], name)):
        index = min(range(count), key=lambda i: (loads[i], len(groups[i]), i))
        groups[index].extend(modules[module])
        loads[index] += costs[module]
    return [sorted(group) for group in groups]


def validate_plan(plan: dict[str, Any]) -> None:
    """Reject corrupt partitions before they can select tests."""
    nodes, groups = plan["nodes"], plan["groups"]
    if not nodes or len(nodes) != len(set(nodes)) or not groups or not all(groups):
        raise ValueError("Empty or duplicate plan inventory")
    if Counter(node for group in groups for node in group) != Counter(nodes):
        raise ValueError("Shard union differs from complete test collection")
    owners: dict[str, int] = {}
    for index, group in enumerate(groups):
        for node in group:
            module = node.split("::", 1)[0]
            if owners.setdefault(module, index) != index:
                raise ValueError("A module spans multiple shards")
    if plan.get("schema") == 2 and "profiles" not in plan:
        raise ValueError("Missing required validation profiles")
    if "profiles" in plan:
        profiles = plan["profiles"]
        if len(profiles) != len(groups) or set(profiles) != {"native", "gnn"}:
            raise ValueError("Missing or foreign required validation profile")
        for profile, group in zip(profiles, groups):
            if any(node_profile(node) != profile for node in group):
                raise ValueError("Shard profile differs from assigned test profile")
    if plan["collection_digest"] != digest(nodes):
        raise ValueError("Collection digest differs")


class Inventory:
    """Use pytest's actual collection and lifecycle, including setup failures."""

    def __init__(self, plan: dict[str, Any] | None = None, index: int = 0) -> None:
        self.nodes: list[str] = []
        self.finished: list[str] = []
        self.skipped: list[str] = []
        self.plan, self.index = plan, index

    @pytest.hookimpl(trylast=True)
    def pytest_collection_modifyitems(self, config: Any, items: list[Any]) -> None:
        """Check the complete inventory before selecting this shard's tests."""
        self.nodes = sorted(item.nodeid for item in items)
        if self.plan is None:
            return
        expected_nodes = self.plan["nodes"]
        if "profiles" in self.plan:
            profile = self.plan["profiles"][self.index]
            expected_nodes = [node for node in expected_nodes if node_profile(node) == profile]
        if self.nodes != expected_nodes:
            missing = sorted(set(expected_nodes) - set(self.nodes))
            extra = sorted(set(self.nodes) - set(expected_nodes))
            raise pytest.UsageError(
                f"Current collection differs from plan: missing={missing!r}; extra={extra!r}"
            )
        selected = set(self.plan["groups"][self.index])
        rejected = [item for item in items if item.nodeid not in selected]
        items[:] = [item for item in items if item.nodeid in selected]
        config.hook.pytest_deselected(items=rejected)

    def pytest_runtest_logfinish(self, nodeid: str) -> None:
        """Record completion even when setup or the test itself has failed."""
        self.finished.append(nodeid)

    def pytest_runtest_logreport(self, report: Any) -> None:
        """Retain skips so the complete-execution verifier can reject them."""
        if report.skipped:
            self.skipped.append(report.nodeid)


def verify_results(plan: dict[str, Any], results: list[dict[str, Any]]) -> None:
    """Require every planned test exactly once and every shard successful."""
    validate_plan(plan)
    if sorted(result["index"] for result in results) != list(range(len(plan["groups"]))):
        raise ValueError("Missing, duplicate or foreign shard receipts")
    for result in results:
        expected = plan["groups"][result["index"]]
        if result["plan_digest"] != digest(plan) or result["exit_code"] != 0:
            raise ValueError("Unsuccessful or mismatched shard receipt")
        if Counter(result["finished"]) != Counter(expected) or result["skipped"]:
            raise ValueError("Missing, duplicated or skipped test execution")


def record_shard_result(
    plan: dict[str, Any], index: int, directory: Path, inventory: Inventory, status: int,
) -> None:
    """Bind actual pytest lifecycle events to the produced coverage bytes."""
    coverage_file = directory / f".coverage.shard-{index}"
    junit = directory / "junit.xml"
    result = {"index": index, "plan_digest": digest(plan), "exit_code": int(status),
              "finished": inventory.finished, "skipped": inventory.skipped,
              "junit_sha256": hashlib.sha256(junit.read_bytes()).hexdigest() if junit.is_file() else None,
              "coverage_sha256": hashlib.sha256(coverage_file.read_bytes()).hexdigest()
              if coverage_file.is_file() else None}
    (directory / "receipt.json").write_text(json.dumps(result, indent=2) + "\n")


def _junit_identity(node: str) -> tuple[str, str]:
    """Match pytest's default JUnit class and name without rewriting parameter IDs."""
    address, bracket, parameters = node.partition("[")
    module, *classes, name = address.split("::")
    return ".".join([module.removesuffix(".py").replace("/", "."), *classes]), name + bracket + parameters


def _verify_junit(path: Path, result: dict[str, Any], nodes: list[str]) -> None:
    """Reconcile pytest's written cases with the planned shard and its lifecycle receipt."""
    if not path.is_file() or path.is_symlink():
        raise ValueError("Missing or linked shard JUnit report")
    payload = path.read_bytes()
    if hashlib.sha256(payload).hexdigest() != result.get("junit_sha256"):
        raise ValueError("Shard JUnit report digest differs from the receipt")
    try:
        root = element_tree.fromstring(payload)
    except element_tree.ParseError as exc:
        raise ValueError("Malformed shard JUnit report") from exc
    # pytest emits one suite, even for a shard spanning multiple test modules.
    if root.tag != "testsuites" or len(root) != 1 or root[0].tag != "testsuite":
        raise ValueError("Unexpected shard JUnit report structure")
    suite = root[0]
    if suite.get("tests") != str(len(nodes)) or any(
        suite.get(key) != "0" for key in ("skipped", "errors", "failures")
    ):
        raise ValueError("Incomplete or unsuccessful shard JUnit totals")
    actual = Counter((case.get("classname"), case.get("name")) for case in suite.findall("testcase"))
    if actual != Counter(map(_junit_identity, nodes)) or any(
        entry.tag in {"skipped", "error", "failure"} for entry in suite.iter()
    ):
        raise ValueError("Missing, repeated, foreign or unsuccessful shard JUnit cases")


def verify_shard_artifacts(plan: dict[str, Any], directory: Path) -> None:
    """Verify retained coverage and complete execution through the CLI's boundary."""
    results = []
    # Inspect exactly the paths that gate.py expands for coverage combine.
    shards = [directory / f"shard-{index}" for index in range(len(plan["groups"]))]
    if set(directory.glob("shard-*")) != set(shards):
        raise ValueError("Missing or foreign shard directories")
    for index, shard in enumerate(shards):
        path = shard / "receipt.json"
        if shard.is_symlink() or path.is_symlink() or not path.is_file():
            raise ValueError("Missing or linked shard receipt")
        result = json.loads(path.read_text())
        if not isinstance(result, dict) or type(result.get("index")) is not int or result["index"] != index:
            raise ValueError("Shard directory differs from receipt index")
        _verify_junit(shard / "junit.xml", result, plan["groups"][index])
        files = list(path.parent.glob(".coverage*"))
        expected = path.parent / f".coverage.shard-{result['index']}"
        if (files != [expected] or expected.is_symlink() or not expected.is_file()
                or hashlib.sha256(expected.read_bytes()).hexdigest() != result["coverage_sha256"]):
            raise ValueError("Missing, foreign or corrupted shard coverage data")
        results.append(result)
    verify_results(plan, results)


def main() -> int:
    """Execute one explicit planning, shard execution or verification operation."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("plan", "run", "verify"))
    parser.add_argument("--project-root", type=Path)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--weights", type=Path, default=Path(".github/ci/module-times.json"))
    parser.add_argument("--count", type=int, default=4)
    parser.add_argument("--index", type=int, default=0)
    parser.add_argument("--results", type=Path, default=Path(".tmp/ci-shards"))
    args = parser.parse_args()
    default_root = Path(__file__).resolve().parents[1]
    # Resolve through the shared boundary in a child process, preserving
    # pytest-cov's ability to measure import-time execution in this process.
    command = [sys.executable, "-c",
               "import sys; from pathlib import Path; sys.path.insert(0,sys.argv[1]+'/src'); "
               "from project_paths import resolve_script_project_root; "
               "print(resolve_script_project_root(Path(sys.argv[1]), "
               "Path(sys.argv[2]) if sys.argv[2] else None))",
               str(default_root), str(args.project_root) if args.project_root else ""]
    os.chdir(subprocess.check_output(command, text=True).strip())
    # The same inherited -k/-m filter at plan and run time could make a
    # partial inventory appear complete. Only this command selects shards.
    os.environ.pop("PYTEST_ADDOPTS", None)
    pytest_root = ["-c", str(Path.cwd() / "pyproject.toml"), f"--rootdir={Path.cwd()}"]
    # Supplied plans must fail on their own contract before requiring Git metadata.
    # Valid plans still require the exact checkout HEAD and source digest below.
    if args.mode != "plan":
        plan = json.loads(args.plan.read_text())
        validate_plan(plan)
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    if args.mode == "plan":
        inventory = Inventory()
        status = pytest.main([*pytest_root, "tests/", "--collect-only",
                              "--validation-profile=full", "-q"], plugins=[inventory])
        if status:
            return int(status)
        weights = json.loads(args.weights.read_text())["modules"]
        native = [node for node in inventory.nodes if node_profile(node) == "native"]
        gnn = [node for node in inventory.nodes if node_profile(node) == "gnn"]
        if not gnn:
            raise ValueError("Required GNN profile has no collected tests")
        plan = {"schema": 2, "head": head, "source_digest": checkout_digest(), "nodes": inventory.nodes,
                "collection_digest": digest(inventory.nodes),
                "groups": partition(native, weights, args.count) + [gnn],
                "profiles": ["native"] * args.count + ["gnn"]}
        validate_plan(plan)
        args.plan.parent.mkdir(parents=True, exist_ok=True)
        with args.plan.open("x") as stream:
            json.dump(plan, stream, indent=2)
        return 0
    if head != plan["head"]:
        raise ValueError("Checkout HEAD differs from plan HEAD")
    if checkout_digest() != plan["source_digest"]:
        raise ValueError("Validation inputs differ from plan inputs")
    if args.mode == "verify":
        verify_shard_artifacts(plan, args.results)
        print(f"Verified {len(plan['nodes'])} test IDs exactly once in {len(plan['groups'])} shards")
        return 0
    if not 0 <= args.index < len(plan["groups"]):
        raise ValueError("Shard index outside plan")
    directory = args.results / f"shard-{args.index}"
    directory.mkdir(parents=True, exist_ok=False)
    os.environ["COVERAGE_FILE"] = str((directory / f".coverage.shard-{args.index}").resolve())
    inventory = Inventory(plan, args.index)
    # Partial shards cannot individually cover all src/. The final aggregate
    # gate combines every shard and enforces the unchanged >=90% threshold.
    profile = plan.get("profiles", ["full"] * len(plan["groups"]))[args.index]
    status = pytest.main([*pytest_root, "tests/", f"--validation-profile={profile}",
                          "--cov=src", "--cov-fail-under=0", "-q",
                          "--durations=0", f"--junitxml={directory / 'junit.xml'}"],
                         plugins=[inventory])
    record_shard_result(plan, args.index, directory, inventory, int(status))
    return int(status)


if __name__ == "__main__":
    raise SystemExit(main())
