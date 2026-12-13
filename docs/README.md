# docs/ — Active Fedference documentation hub

Operational rulebook for the Active Fedference project.
Enforcement varies by file — see [`AGENTS.md`](AGENTS.md)'s REQUIRED vs
AESTHETIC table for what is gate-checked versus convention.

**Apply the software:** [`application-guide.md`](development/application-guide.md) ·
[`../examples/README.md`](../examples/README.md)

**Contract & identity:** [`../ISA.md`](../ISA.md) · [`../README.md`](../README.md) · [`../STANDALONE.md`](../STANDALONE.md)

**Published v1.1.0:**
[GitHub release](https://github.com/ActiveInferenceInstitute/Active_Fedference/releases/tag/v1.1.0)
· [Zenodo DOI `10.5281/zenodo.22149133`](https://doi.org/10.5281/zenodo.22149133).
The DOI identifies the released manuscript. Current checkout verification and
future publication use the [release guide](reference/zenodo-release.md).
The [2026-10-30 reconciliation](research/repository-reconciliation-2026-10-30.md)
retains the earlier runtime and GNN pin observations.

**Prior Zenodo version v1.0.4:** [DOI `10.5281/zenodo.21972644`](https://doi.org/10.5281/zenodo.21972644)
· [GitHub release](https://github.com/ActiveInferenceInstitute/Active_Fedference/releases/tag/v1.0.4)
· [public GitHub repository](https://github.com/ActiveInferenceInstitute/Active_Fedference)
· [Zenodo record](https://zenodo.org/records/21972644) · prior [v1.0.3 record](https://zenodo.org/records/21969756) · [v1.0.2 record](https://zenodo.org/records/21934992) · [v1.0.1 record](https://zenodo.org/records/21919307) · [v0.1.0 record](https://zenodo.org/records/21864004)

## Choose a path

| I want to… | Start here |
| --- | --- |
| Aggregate my own labeled categorical posteriors | [`application-guide.md`](development/application-guide.md); [`../examples/README.md`](../examples/README.md), example 05 |
| Compare the three server rules | [`../examples/README.md`](../examples/README.md), example 02 |
| Exercise direct, process, socket, and replay boundaries | [`../examples/README.md`](../examples/README.md), example 03 |
| Produce and verify an application receipt | [`../examples/README.md`](../examples/README.md), example 05; [`../src/fedference_cli/README.md`](../src/fedference_cli/README.md) |
| Produce and verify a registered research receipt | [`../examples/README.md`](../examples/README.md), example 04; [`../src/fedference_cli/README.md`](../src/fedference_cli/README.md) |
| Understand the mathematical scope | [`core/conceptual-foundations.md`](core/conceptual-foundations.md) |
| Contribute software or documentation | [`development/quickstart.md`](development/quickstart.md); [`development/modularity.md`](development/modularity.md) |
| Reproduce the manuscript surfaces | [`docs/manuscript/guides/rendering_pipeline.md`](manuscript/guides/rendering_pipeline.md) |
| Run or resume bounded analysis | [`development/staged-analysis.md`](development/staged-analysis.md) |
| Export and verify the GNN sentinel model | [GNN model exchange](operations/gnn-model-exchange.md) |
| Audit a release boundary | [`reference/verification-commands.md`](reference/verification-commands.md); [`reference/zenodo-release.md`](reference/zenodo-release.md) |

## Subfolders

| Folder | Purpose |
| --- | --- |
| [`core/`](core/README.md) | Science narrative, architecture, experiments & artifacts |
| [`development/`](development/README.md) | Agent rules, quickstart, modularity, testing, style |
| [`manuscript/`](manuscript/README.md) | PDF/web pipeline, accessibility boundary, tokens & labels |
| [`operations/`](operations/README.md) | Output layout, troubleshooting, FAQ |
| [`reference/`](reference/README.md) | Verification, API/schema stability, and Zenodo release boundary |
| [`research/`](research/README.md) | Indexed scholarship, claim, statistical, visual, complexity, RedTeam, runtime/composability, and CLI/orchestration audits |
| [`security/`](security/README.md) | Runtime/development trust boundaries, abuse paths, mitigations, and no-claim constraints |
| [`todo/`](todo/README.md) | Scoped forward roadmap pages linked from `TODO.md` |

For one entry per maintained documentation page, use the
[flat documentation index](documentation-index.md).

## Read order (new contributors)

1. [`../README.md`](../README.md) — project pitch and run commands
2. [`application-guide.md`](development/application-guide.md) — adapt the software to caller-owned posteriors
3. [`../examples/README.md`](../examples/README.md) — deterministic public-API example ladder
4. [`development/quickstart.md`](development/quickstart.md) — contributor and reviewer-snapshot reproduction
5. [`core/conceptual-foundations.md`](core/conceptual-foundations.md) — why this project exists
6. [`operations/faq.md`](operations/faq.md) — common questions

## Read order (agents)

1. [`development/agent_instructions.md`](development/agent_instructions.md) — repository editing rules and visual QA
2. [`core/architecture.md`](core/architecture.md) — layer boundaries
3. [`development/testing_philosophy.md`](development/testing_philosophy.md) — zero mocks + coverage
4. [`development/modularity.md`](development/modularity.md) — before adding software, scripts, reports, figures, or documentation
5. [`docs/manuscript/guides/rendering_pipeline.md`](manuscript/guides/rendering_pipeline.md) — before editing outputs
6. [`docs/manuscript/guides/accessibility.md`](manuscript/guides/accessibility.md) — before accessibility or publication-surface claims
7. [`development/style_guide.md`](development/style_guide.md) — before editing source
8. [`docs/manuscript/guides/tokens-and-labels.md`](manuscript/guides/tokens-and-labels.md) — before editing manuscript prose
9. [`reference/zenodo-release.md`](reference/zenodo-release.md) — before reserving, updating, uploading, or publishing a DOI deposition

## Reader paths

- **Repository maintenance and GNN exchange:** use the
  [GNN model exchange guide](operations/gnn-model-exchange.md) for current
  commands and the [2026-10-27 review](research/repository-review-2026-10-27.md)
  for its dated evidence and scopes.
- **Active-inference readers:** begin with the Friston belief-sharing mechanism
  and categorical recovery identity in
  [`core/conceptual-foundations.md`](core/conceptual-foundations.md), then follow
  the POMDP and belief-sharing modules in
  [`core/architecture.md`](core/architecture.md).
- **Federated-learning readers:** begin with PVI/FedGVI client objectives,
  source-protocol parity, site factors/cavities, and the three distinct server
  aggregation rules in [`core/architecture.md`](core/architecture.md), then
  inspect the registry/receipt boundary in
  [`core/experiments-and-artifacts.md`](core/experiments-and-artifacts.md).
- **Implementation-first readers:** run the numbered programs in
  [`application-guide.md`](development/application-guide.md) and
  [`../examples/README.md`](../examples/README.md), then use
  [`reference/verification-commands.md`](reference/verification-commands.md)
  for the example, distribution, and release-boundary probes.

## Before modifying…

| Task | Read first |
| --- | --- |
| `src/fedference/*` | [`core/architecture.md`](core/architecture.md), [`development/style_guide.md`](development/style_guide.md) |
| `src/fedference_cli/*`, `src/analysis/*`, or `src/publication/*` | [`development/modularity.md`](development/modularity.md), [`core/architecture.md`](core/architecture.md) |
| `tests/*` | [`development/testing_philosophy.md`](development/testing_philosophy.md) |
| `docs/manuscript/*.md` | [`docs/manuscript/guides/tokens-and-labels.md`](manuscript/guides/tokens-and-labels.md), [`../manuscript/SYNTAX.md`](manuscript/SYNTAX.md) |
| `scripts/*` | [`core/architecture.md`](core/architecture.md), [`../scripts/AGENTS.md`](../scripts/AGENTS.md) |
| `examples/*` | [`../examples/README.md`](../examples/README.md), [`development/modularity.md`](development/modularity.md) |
| Federation transport / deployment | [`security/active_fedference-threat-model.md`](security/active_fedference-threat-model.md), [`todo/true-multi-machine-federation.md`](todo/true-multi-machine-federation.md) |
| Pipeline / `output/` | [`operations/output-layout.md`](operations/output-layout.md) |
| Roadmap / TODO scope | [`todo/README.md`](todo/README.md), [`../TODO.md`](../TODO.md) |

## Contributor verification

```bash
uv run --locked --extra dev pytest tests/ \
  --cov=src --cov-fail-under=90 -q
```

Full probe list: [`reference/verification-commands.md`](reference/verification-commands.md).

Mermaid diagrams are deliberately kept in the Markdown source for GitHub and
local readers. Every block in `README.md` and `docs/` has one non-empty
`accTitle`, one non-empty `accDescr`, quoted punctuation-bearing labels, and an
immediately adjacent plain-language text equivalent. The validator discovers
the live diagram count rather than relying on a fixed inventory. Every block
must pass the static contract and, before a release render, an actual Mermaid
CLI SVG probe:

```bash
uv run --locked python scripts/validate_mermaid.py
uv run --locked python scripts/validate_mermaid.py --render --renderer npx \
  --output-dir .tmp/mermaid-render
```

## Index

Technical file inventory and REQUIRED vs AESTHETIC table:
[`AGENTS.md`](AGENTS.md).

## How does a local belief enter the aggregate?

Follow one client’s contribution through
[aggregation](manuscript/07_methods_aggregation.md) and
[belief sharing](manuscript/08_methods_belief_sharing.md). Record the shared state
support and the weight of each contribution. If the information overlaps, the number of
messages alone cannot justify treating their evidence as independent.
