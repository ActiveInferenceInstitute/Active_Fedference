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
| [`dependabot.yml`](dependabot.yml) | Weekly Dependabot updates for the `uv` lock and pinned GitHub Actions, with a 7-day cooldown. NumPy `>=2.5.5` and SciPy `>=1.18.1` are ignored to preserve the supported Python 3.11 profile (#108); the universal lock carries newer split versions for Python 3.12+. |
| [`gnn-pin.json`](gnn-pin.json) | Canonical GNN importer pin (`gnn-importer-pin/v1`): `ActiveInferenceInstitute/Generalized_Notation_Notation` at `v6.0.0`, commit `fe5f9cc0d717e71e3855e0029843da4cc98ef3d4`. |
| [`GNN.md`](GNN.md) | The pinned GNN conformance pointer: what the `gnn-shard` job parses, bootstraps, and runs. |
| [`ci/module-times.json`](ci/module-times.json) | Baseline per-module durations that `scripts/ci_shards.py` uses to balance whole test modules across shards. Scheduling weights only — not a hosted speed guarantee. |

The workflow is a thin caller: each step invokes one documented arm from
[`../scripts/gate.py`](../scripts/gate.py). A command change belongs in that
arm, not as a second copy in the workflow.

## Public integration evidence

This table is the single authority for which evidence permits a merge into
public `main`. README, AGENTS, [ISC-242](../ISA.md), the
[testing guide](../docs/development/testing_philosophy.md#coverage-gate) and
[TODO](../TODO.md) link here.

**Decision of 22 December 2026**, recorded for
[#93](https://github.com/ActiveInferenceInstitute/Active_Fedference/issues/93).
The Institute's President was asked whether full local test results can replace
GitHub's automatic checks while those are off, for ordinary changes, with
releases still waiting for the rebuilt results. The President agreed. Two rules follow.

- While the hosted `ci` workflow is enabled, its checks govern.
- While it is disabled, a complete [local merge gate](#local-merge-gate) on the
  exact candidate permits an ordinary development merge. A release or
  publication still needs the rebuilt analysis tracked in
  [#85](https://github.com/ActiveInferenceInstitute/Active_Fedference/issues/85),
  a full validation receipt, final hydration and rendering, and its own tag and
  release approvals.

That question did not cover the five operating details below. They were first
written as working defaults, chosen to permit the least. On 22 December 2026
**the President confirmed all five as written**. They stay in force until a
maintainer changes them.

| Detail | Confirmed rule |
| --- | --- |
| Who verifies the outage | The person merging. They read the state from `GET /repos/ActiveInferenceInstitute/Active_Fedference/actions/workflows/ci.yml` immediately before the merge and record it, with the time, in the pull request. |
| What counts as an outage | The API reports `ci` as disabled. A slow, queued or failing run on an enabled workflow does not count. The state shows that the checks are off. It does not show why. |
| Which revision is covered | One candidate commit and its tree, built on the live `main`. Pull requests may be tested together as one combined tree, then merged consecutively, if the resulting `main` has that same tree. |
| Which changes are ordinary | Source, tests, documentation and tooling. A change to the lock, an action pin or a workflow also needs the dependency row below and a maintainer's approval on that pull request. |
| When it ends | As soon as `ci` is enabled, new merges wait for hosted results. The first completed run on `main` closes the outage. Record its URL. |

| Situation | What to verify and retain | Disposition |
| --- | --- | --- |
| Before a public push | Refresh the public base. Audit every newly reachable commit, tree, path and blob, including deleted files, under the [standalone rules](../STANDALONE.md#repository-boundary). | Resolve confidentiality, size and ownership findings before pushing. |
| Ordinary development | Identify the PR head, live base, proposed merge commit and tree, and workflow revision. With `ci` enabled, record the hosted run. With `ci` disabled, record the outage and the local merge gate on the proposed merge tree. | Merge on hosted success, or on the complete local gate during a recorded outage. Applicable review requirements and explicit draft holds still apply. |
| Dependency or workflow change | Verify the actual lock and action pins. Run the full gate and repeat both distribution builds with a fixed source epoch. Compare wheel and source bytes separately and test each installed package outside the checkout. | A successful resolver or isolated build covers only that step. Requalify all affected inputs. |
| Full gate | Retain the complete collection, four native shards, [pinned GNN](GNN.md) shard, result identities, JUnit, coverage files, Python 3.13 compatibility and final job results. Require every planned ID exactly once, zero skips or failures, and at least 90% combined line and branch coverage. | Check the remaining clean-checkout, invariant, package, reader, freshness and local bundle steps in the workflow. The prerequisite guard alone cannot certify them. The [local merge gate](#local-merge-gate) says which of these steps a development merge needs. |
| Publication inputs changed | Follow the [producer sequence](../docs/manuscript/guides/rendering_pipeline.md) from the earliest invalidated stage. A changed lock invalidates analysis. Test and workflow edits invalidate validation. | Preserve the old snapshot. Require fresh analysis, real validation, final hydration, render and verification before a release or publication, or any claim of current publication evidence. An ordinary development merge may leave this evidence stale. Record that it is stale. |
| Hosted success | Match the event, run and attempt to the reviewed head and actual tested tree, workflow and base. Check all required jobs and the final gate. | Counts only for the recorded revision and scope. |
| Failed, pending, skipped, cancelled or superseded | Retain each actual outcome and diagnostics. A superseded run may skip the final job. | No successful result transfers to a replacement head. Resolve live failures and recheck the current candidate. |
| Stale evidence | A source, base or workflow revision changed. Recompute the proposed merge and compare its inputs with the recorded run. | Repeat applicable checks for the new revision, hosted or local. Never relabel an old green run. |
| Hosted run never started | Record the observation time, head and base, workflow state, run listing and missing checks. A disabled workflow alone does not establish an organization billing outage. | Record **unavailable**. It is never a pass. Integration then depends on the local merge gate and the outage rules above. |
| After integration | Read back the actual public main commit, its tree and resulting checks. Retain the head and merge records separately. | Recheck final main. Tag, release, reviewer verdict and publication authority remain separate under ISC-242. |

Keep the command, environment, source identities, attempt URLs, logs and
artifact digests together in the review record. Preserve failed attempts as
well as the successful rerun. Store private diagnostics outside public Git.
Copy the evidence needed for review before hosted artifacts expire.

### Local merge gate

Run every step on one clean checkout of the exact candidate, and keep each
result under its own label.

1. `scripts/gate.py lint`, `types`, `metadata` and `docs`.
2. `scripts/gate.py plan`, then `shard --index 0` to `3`.
3. `scripts/gate.py bootstrap`, then `gnn`, as [`GNN.md`](GNN.md) describes.
4. `scripts/gate.py verify`: every planned test exactly once, no failure or
   skip, and at least 90% combined line and branch coverage.
5. `scripts/gate.py fast` on Python 3.13.
6. The clean-checkout probe, the numerical invariants, and the repeated wheel
   and source builds with their installed-package checks, as in the `gate` job.

One failed, skipped or missing test means the gate has not passed, even when
the cause is the test machine. Fix the machine and run the whole shard again.

The later `gate` steps (publication package, rendered surface, pipeline
freshness and release bundle) are publication evidence. Run them and record the
results. Stale evidence there holds a release, not an ordinary development
merge. Once `ci` is enabled its `gate` job runs every step, so stale
publication evidence will hold merges again until
[#85](https://github.com/ActiveInferenceInstitute/Active_Fedference/issues/85)
is complete.

**Worked example.** On 21 December 2026
[PR #91](https://github.com/ActiveInferenceInstitute/Active_Fedference/pull/91)
at `ba03c746592360e866b25f0a7166be1ebb1314d3` targeted main
`34dda0fdd4cdf0159d4ab6436becfeb012b90de8`. The API reported `ci` as
`disabled_manually`, and the head had no hosted checks. Its focused smoke checks
passed locally. Under this table that is still not enough: the hosted result is
**unavailable** and focused checks are not the local merge gate. The pull
request may merge once the complete gate passes on a tree that contains it and
the live base, with the outage recorded in the pull request. Its merge would say
nothing about the publication evidence in #85. The example covers only that pair.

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
