# `.github/` — CI and repository automation

GitHub-facing automation for
`ActiveInferenceInstitute/Active_Fedference`. This folder holds the CI
workflow, dependency-update configuration, and the shard-scheduling weights used
by the test planner. The authoritative project documentation remains
[`../README.md`](../README.md) and [`../docs/README.md`](../docs/README.md).

## Contents

| Path | Purpose |
| --- | --- |
| [`workflows/ci.yml`](workflows/ci.yml) | The `ci` workflow: fast source checks, the sharded native test suite, the pinned GNN conformance lane, Python 3.13 compatibility smoke, and the combined release gate. Every command sequence is a `scripts/gate.py` arm. |
| [`dependabot.yml`](dependabot.yml) | Weekly Dependabot updates for the `uv` lock and pinned GitHub Actions, with a 7-day cooldown. |
| [`gnn-pin.json`](gnn-pin.json) | Canonical GNN importer pin (`gnn-importer-pin/v1`): `ActiveInferenceInstitute/Generalized_Notation_Notation` at `v6.0.0`, commit `574a43ed25670d52e1e6c0a8418ab25cb2f47041`. |
| [`GNN.md`](GNN.md) | The pinned GNN conformance pointer: what the `gnn-shard` job parses, bootstraps, and runs. |
| [`ci/module-times.json`](ci/module-times.json) | Baseline per-module durations that `scripts/ci_shards.py` uses to balance whole test modules across shards. Scheduling weights only — not a hosted speed guarantee. |

The workflow is a thin caller: each step invokes one documented arm from
[`../scripts/gate.py`](../scripts/gate.py). A command change belongs in that
arm, not as a second copy in the workflow.

## Public integration evidence

[ISC-242](../ISA.md) and the [testing guide](../docs/development/testing_philosophy.md#coverage-gate)
require hosted success for the reviewed revision. [PR #57](https://github.com/ActiveInferenceInstitute/Active_Fedference/pull/57)
identified local checks as evidence during the reported outage. The
[release ladder](../docs/todo/release-and-verification-ladder.md#candidate-gate-before-each-public-branch-push)
also describes local reproduction for a specific publication lineage.
**The scope of an outage exception remains undecided in
[#93](https://github.com/ActiveInferenceInstitute/Active_Fedference/issues/93).**
Keep every applicable check while that decision is open.

| Situation | What to verify and retain | Disposition |
| --- | --- | --- |
| Before a public push | Refresh the public base. Audit every newly reachable commit, tree, path and blob, including deleted files, under the [standalone rules](../STANDALONE.md#repository-boundary). | Resolve confidentiality, size and ownership findings before pushing. |
| Ordinary development | Identify the PR head, live base, proposed merge commit and tree, and workflow revision. Record local lint, types, metadata, docs and native tests on the reviewed head. Verify the corresponding integration tree against that base. | Check the live hosted run, applicable review requirements and any explicit draft holds. A local pass alone cannot resolve the open outage decision. |
| Dependency or workflow change | Verify the actual lock and action pins. Run the full gate and repeat both distribution builds with a fixed source epoch. Compare wheel and source bytes separately and test each installed package outside the checkout. | A successful resolver or isolated build covers only that step. Requalify all affected inputs. |
| Full gate | Retain the complete collection, four native shards, [pinned GNN](GNN.md) shard, result identities, JUnit, coverage files, Python 3.13 compatibility and final job results. Require every planned ID exactly once, zero skips or failures, and at least 90% combined line and branch coverage. | Check the remaining clean-checkout, invariant, package, reader, freshness and local bundle steps in the workflow. The prerequisite guard alone cannot certify them. |
| Publication inputs changed | Follow the [producer sequence](../docs/manuscript/guides/rendering_pipeline.md) from the earliest invalidated stage. A changed lock invalidates analysis. Test and workflow edits invalidate validation. | Preserve the old snapshot. Require fresh analysis, real validation, final hydration, render and verification before claiming current publication evidence. |
| Hosted success | Match the event, run and attempt to the reviewed head and actual tested tree, workflow and base. Check all required jobs and the final gate. | Counts only for the recorded revision and scope. |
| Failed, pending, skipped, cancelled or superseded | Retain each actual outcome and diagnostics. A superseded run may skip the final job. | No successful result transfers to a replacement head. Resolve live failures and recheck the current candidate. |
| Stale evidence | A source, base or workflow revision changed. Recompute the proposed merge and compare its inputs with the recorded run. | Repeat applicable checks for the new revision. Never relabel an old green run. |
| Hosted run never started | Record the observation time, head and base, workflow state, run listing and missing checks. A disabled workflow alone does not establish an organization billing outage. | Record **unavailable**. Keep local evidence separate and hold any integration that depends on an exception. |
| After integration | Read back the actual public main commit, its tree and resulting checks. Retain the head and merge records separately. | Recheck final main. Tag, release, reviewer verdict and publication authority remain separate under ISC-242. |

Keep the command, environment, source identities, attempt URLs, logs and
artifact digests together in the review record. Preserve failed attempts as
well as the successful rerun. Store private diagnostics outside public Git.
Copy the evidence needed for review before hosted artifacts expire.

An outage decision still needs a named maintainer, evidence of the cause
and scope, the exact revisions and PR classes covered, the required local
checks and reviews, and an expiry or restoration condition. Record who
verified the outage and when ordinary hosted operation resumed. A newly
available run must be assessed on its own result.

**Worked example, 2026-12-21 UTC.** [PR #91](https://github.com/ActiveInferenceInstitute/Active_Fedference/pull/91)
at `ba03c746592360e866b25f0a7166be1ebb1314d3` targeted main
`34dda0fdd4cdf0159d4ab6436becfeb012b90de8`. Its local smoke checks addressed
the test launcher. The PR was a draft, the CI workflow was manually disabled
and there were no hosted checks on that head. The base already included the
lock update tracked by [#85](https://github.com/ActiveInferenceInstitute/Active_Fedference/issues/85).
The local fixture results could establish neither a hosted pass nor fresh
analysis. The draft remained on hold. This example applies only to that pair.

## Workflow jobs

The `ci` workflow runs on pushes to `main`, on every pull request, and on manual
dispatch.

1. **Fast source checks** — `scripts/gate.py lint`, `types`, `metadata`, and
   `docs` (Ruff, mypy, the metadata emitter-consistency check, and the
   Mermaid/docs contract).
2. **Complete test inventory** — `scripts/gate.py plan` collects every test and
   balances whole modules into four shards.
3. **Native-profile shards** (`0`–`3`) — `scripts/gate.py shard --index N` runs
   the balanced native test shards with coverage and timing evidence retained
   even on failure.
4. **GNN conformance (pinned)** — `gnn-shard` checks out the importer release
   from `.github/gnn-pin.json` and the backend revision from
   `src/fedference/config/gnn-backend-lock.json`. `scripts/gate.py bootstrap`
   qualifies the `cpython312-cpu` runtime from the backend checkout.
   `scripts/gate.py gnn` runs the shared pin and specification checks from
   the importer release and the required GNN tests against the qualified
   backend. See [`GNN.md`](GNN.md).
5. **Python 3.13 compatibility smoke** — `scripts/gate.py fast` runs the
   non-slow, non-publication suite on Python 3.13.
6. **Gate** — `scripts/gate.py verify` requires every prerequisite through
   `scripts/ci_gate.py`, verifies complete shard execution, and combines
   coverage under the 90% floor; the remaining release probes (clean-checkout,
   numerical invariants, package/rendered-surface validation, pipeline
   freshness, and the release-bundle build and verify) run as separate gate
   steps.

The gate runs under `always() && !cancelled()`, so a superseded pull-request
head cannot record a permanent failure on the merge commit.

## Run the gate arms locally

```bash
uv run --locked python scripts/gate.py lint
uv run --locked python scripts/gate.py types
uv run --locked python scripts/gate.py metadata
uv run --locked python scripts/gate.py docs
uv run --locked python scripts/gate.py fast
uv run --locked python scripts/gate.py plan
uv run --locked python scripts/gate.py shard --index 0
uv run --locked python scripts/gate.py verify
uv run --locked python scripts/gate.py full
uv run --locked python scripts/gate.py all
```

`--dry-run` prints the exact commands without running them. `--keep-going`
continues after a failing arm command. The `full` and `all` arms are the
complete matrix and remain local/CI-only; `bootstrap` and `gnn` need the pinned
GNN runtime; `verify` needs the shard artifacts from a prior `shard` or `full`
run. `--project-root PATH` runs an arm in a standalone checkout.

See
[`../docs/reference/verification-commands.md`](../docs/reference/verification-commands.md)
for the complete probe list. Regenerate `ci/module-times.json` deliberately when
the test tree changes materially; it is a scheduling input, not release
evidence.
