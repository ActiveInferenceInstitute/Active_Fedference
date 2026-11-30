# docs/ — Agent-facing documentation hub

Technical index for `docs/`. Navigation hub:
[`README.md`](README.md).

## File inventory

| Path | Purpose |
| --- | --- |
| **Hub** | |
| `README.md` | Navigation, read order, task routing |
| `development/application-guide.md` | Install, input contract, method/interface selection, diagnostics, local federation, and CLI receipts |
| `documentation-index.md` | Flat inventory of every maintained Markdown page under `docs/` |
| `AGENTS.md` | This index; REQUIRED vs AESTHETIC |
| **core/** | |
| `core/README.md` | Core-document index and routing to science, architecture, and artifact contracts |
| `core/conceptual-foundations.md` | Friston × FedGVI bridge; three robustness axes; protocol, hierarchy, and transport boundaries |
| `core/architecture.md` | Layer contract; domain, protocol, evidence, CLI, optional-Torch, and publication module map |
| `core/experiments-and-artifacts.md` | Existing studies, planned registry lanes, artifacts, receipts, and producer graph |
| **development/** | |
| `development/README.md` | Development-document index and editing/test routing |
| `development/agent_instructions.md` | Repository editing rules, visual QA, and pre-submit checklist |
| `development/quickstart.md` | First green run |
| `development/testing_philosophy.md` | Zero-mock; test inventory |
| `development/style_guide.md` | Seven coding/manuscript rules |
| `development/modularity.md` | Cross-layer extension and orchestration contract |
| `development/staged-analysis.md` | External frozen stages, idempotent checkpoints, budgets, cancellation and short imports |
| [`development/api-retirement-20261027.md`](development/api-retirement-20261027.md) | Reviewed migration inventory preserving scientific controls and historical readers/evidence |
| **docs/manuscript/** | |
| `manuscript/README.md` | Canonical paper sources and rendering commands |
| `manuscript/guides/README.md` | Companion publication and accessibility documentation |
| `docs/manuscript/guides/accessibility.md` | Canonical HTML accessibility contract, PDF/UA no-claim boundary, and manual release review |
| `docs/manuscript/guides/rendering_pipeline.md` | Analysis → variables → PDF |
| `docs/manuscript/guides/tokens-and-labels.md` | Token groups; links to SYNTAX.md |
| **operations/** | |
| `operations/README.md` | Operations-document index and output/review routing |
| `operations/gnn-model-exchange.md` | Sentinel exchange procedure and importer, parser-cache, and backend source ownership |
| `operations/output-layout.md` | Producer-owned tracked reviewer snapshot; disposable review scratch under `.tmp/` |
| `operations/troubleshooting.md` | Symptom → fix |
| `operations/faq.md` | FAQ; link to STANDALONE |
| **reference/** | |
| `reference/verification-commands.md` | ISA probes; copy-paste commands |
| `reference/api-stability.md` | Public API/schema compatibility and deprecation policy |
| `reference/zenodo-release.md` | Published v1.0.4 metadata and safe next-version/update/upload/verify/publish boundary |
| `reference/README.md` | Reference-document index and metadata/release boundary signposts |
| **research/** | |
| `research/README.md` | Research-audit index, read order, and source-currentness boundary |
| `research/repository-reconciliation-2026-10-30.md` | Dated local/remote and runtime observations, interrupted-work reconciliation, and staged validation plan |
| [`research/release-state-20261027.md`](research/release-state-20261027.md) | Dated hosted-byte observation; certification obligations remain open |
| `research/repository-review-2026-10-27.md` | Dated sync/GNN review, retained negative control, normalization finding, and engineering/scientific follow-up scopes |
| `research/literature-audit.md` | Primary-source scholarship and evidence-transfer boundaries |
| `research/manuscript-claim-audit.md` | Manuscript-wide claim-status ledger |
| `research/visual-claim-audit.md` | Figure, caption, uncertainty, and accessibility claim audit |
| `research/extended-statistical-audit-2026-07-14.md` | Dated statistical and numerical audit |
| `research/first-principles-redteam-review-2026-07-16.md` | First-principles and adversarial boundary review |
| `research/runtime-surface-composability-review-2026-07-17.md` | Runtime-surface and composition review |
| `research/computational-complexity-audit-2026-07-28.md` | Symbolic complexity and timing-diagnostic boundary |
| `research/cli-modularity-review-2026-08-15.md` | Installed CLI, orchestration, and documentation follow-up |
| **source package docs** | |
| `../src/fedference_cli/README.md` | Installed CLI module map, stable facade, and extension recipe |
| `../src/fedference_cli/AGENTS.md` | Package-local CLI boundary and testing rules |
| **security/** | |
| `security/README.md` | Security navigation and current no-deployment boundary |
| `security/active_fedference-threat-model.md` | Repository-grounded assets, trust boundaries, attacker capabilities, threats, controls, and MAJ-4A review paths |
| **todo/** | |
| `todo/README.md` | Scoped forward roadmap index linked from `../TODO.md` |
| `todo/*.md` | One decision-complete page per open TODO item |

## REQUIRED vs AESTHETIC

| Path | Status | Enforcing gate / source of truth |
| --- | --- | --- |
| `src/fedference/*.py` | REQUIRED | Coverage ≥90%; ISC probes in [`../ISA.md`](../ISA.md) |
| `src/analysis/workflow.py` | REQUIRED | Pipeline stage 4; `tests/analysis/test_workflow.py` |
| `src/analysis/artifacts.py` | REQUIRED | Canonical Stage-02 artifact declaration; `tests/analysis/test_artifacts.py` and `tests/test_scripts_smoke.py` |
| `src/analysis/report_schemas.py` | REQUIRED | Report/figure write-boundary schemas + figure dependency contracts; `tests/analysis/test_report_schemas.py` |
| `src/fedference_cli/` | REQUIRED | Installed CLI facade, command dispatch, output isolation, and receipt contracts; `tests/test_fedference_cli.py` |
| `src/figures/*.py` | REQUIRED | Figure generators (one module per figure); `tests/figures/` |
| `README.md`, `docs/**/*.md` Mermaid blocks | REQUIRED | `scripts/validate_mermaid.py` enforces accessible names, descriptions, quoted punctuation, and adjacent text equivalents; renderer probe for release review |
| `src/manuscript_variables.py` | REQUIRED | `tests/test_manuscript_variables.py`; live tokens |
| `src/experiment_config.py` | REQUIRED | `tests/test_experiment_config.py` |
| `src/fedference/config/hierarchical_layers.yaml` | REFERENCE | Human-readable mirror of the defaults in `build_3level_world`; `tests/fedference/test_hierarchical_layers_yaml.py` gates acuity, goal bonus, and canonical prior drift |
| `tests/` (all `test_*.py`) | REQUIRED | Coverage gate |
| `../examples/*.py`, `../examples/README.md` | REQUIRED | Real subprocess smoke in `tests/test_examples.py`; Ruff and runtime-surface gates; source-distribution membership |
| `tests/conftest.py` | REQUIRED | `MPLBACKEND=Agg` + `sys.path` |
| `scripts/analysis_stages.py` | REQUIRED | External bounded publication stages and guarded import |
| `scripts/02_run_analysis.py` | Optional adapter | Temporary smoke or explicit frozen-checkpoint assembly |
| `scripts/z_generate_manuscript_variables.py` | REQUIRED | Token hydration before PDF |
| `scripts/01_run_invariants.py` | AESTHETIC | Local invariant runner |
| `scripts/00_preflight.py` | AESTHETIC | Pre-render warnings |
| `scripts/generate_api_docs.py` | AESTHETIC | `output/docs/api_reference.md` |
| `docs/manuscript/config.yaml` | REQUIRED | Render + experiment config |
| `docs/manuscript/*.md` | REQUIRED | PDF source (after substitution) |
| `docs/manuscript/references.bib` | REQUIRED | Citations |
| `docs/manuscript/preamble.md` | REQUIRED | LaTeX preamble |
| `docs/manuscript/SYNTAX.md` | AESTHETIC (partly gated) | Authoritative label registry (humans/agents); `tests/test_docs_contract.py::test_manuscript_syntax_registry_references_live_files` gates referenced-file existence and one stale-string check |
| `docs/todo/**` | REQUIRED | `tests/test_docs_contract.py` link and scope checks |
| `docs/**` | AESTHETIC (partly gated) | Docs contract catches critical drift, requires hub/section-index reachability, and validates local links; `development/application-guide.md` is the canonical caller path |
| `../ISA.md` | REQUIRED (contract) | Acceptance criteria |
| `../README.md`, `../AGENTS.md` | AESTHETIC (load-bearing) | Onboarding |

"AESTHETIC" means no domain-specific gate fails when the file rots — still
update it when behaviour changes. The documentation contract nevertheless
discovers every `docs/**/*.md` page and checks its local links, stale-claim
language, future multi-machine wording, and Mermaid fences.

## Verification commands

See [`reference/verification-commands.md`](reference/verification-commands.md).

## Cross-references

- [`../AGENTS.md`](../AGENTS.md) — project technical reference (slim)
- [`../manuscript/AGENTS.md`](manuscript/AGENTS.md) — manuscript editing
- [`../src/AGENTS.md`](../src/AGENTS.md) — source tree contract
- [`../tests/AGENTS.md`](../tests/AGENTS.md) — test tree contract
- [`../scripts/AGENTS.md`](../scripts/AGENTS.md) — script contract
