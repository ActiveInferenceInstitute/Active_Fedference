# Reproducibility: execution record and application integrity {#sec:reproducibility}

This section records the inputs needed to reproduce the analysis and the
validation status of this manuscript. Values enter the manuscript through
generated fields. The final publication checks compare source, analysis and
validation records before accepting the rendered artifacts
[@peng2011reproducible]. Draft and provisional copies can precede these checks.

## Determinism contract for seeded scientific results {#sec:repro-determinism}

Reproducing a seeded study requires the corresponding source, data,
configuration, seed and software environment. The determinism contract
specifies which numerical results are compared and at what tolerance.

**Seed.** The global seed is {{EXPERIMENT_SEED}}, threaded through every
`np.random.default_rng(seed)`; the global `np.random` state is never used.

**Assertions.** Recovery identities use exact or machine-tolerance assertions;
seeded study reports are regression-tested for repeatability under the recorded
software environment. Rendered PDF/HTML/slide containers are validated as fresh
publication products but are not claimed byte-identical across toolchain
versions.

**Execution.** No mocks are used: every test is a genuine computation on small
categorical distributions or a seeded simulation under this repository's
explicit no-mocks policy.

## Application integrity and solver-health receipts {#sec:repro-application-integrity}

The labeled own-data path produces a different evidentiary object from a
research report. It validates one-dimensional categorical inputs, hashes the
canonical semantic request, delegates once to the shared aggregation domain,
and records numerical health without adding a decision or interpretation.

The application flow in [@fig:application-integrity-flow] reads from top to bottom. Panel A follows
validation and canonical hashing; Panel B places the exact two-by-two
`solver_status` key below the result classifier; Panel C separates the upper
atomic-write row from the lower verification lane. Invalid inputs or unsafe
destinations fail before directory creation. Non-nominal numerical results
retain their artifacts and return a distinct status rather than being silently
promoted or discarded.

An application receipt can verify artifact integrity and, when requested and
available, source equivalence. Requiring nominal solver health adds a numerical
gate. None of those levels establishes calibration, domain suitability,
scientific validity, decision correctness, or acceptance.

![The labeled application path separates fail-closed request and destination checks from retained non-nominal results. Source relation: source-owned labeled-aggregation, solver-health, artifact, and receipt contracts; status: deterministic implementation map, not an experiment. Panel A follows labeled JSON or Python input through strict schema and one-dimensional shape validation, canonical semantic hashing, a destination-and-required-provenance safety gate, and one delegation to the shared aggregation result. Its two dashed rejection branches distinguish an invalid request from an unsafe destination or unavailable required provenance; both exit 2 before directory creation. Panel B classifies convergence and fallback state, then gives the exact two-by-two `solver_status` key: `nominal`, `converged_with_fallback`, `not_converged`, and `not_converged_with_fallback`. Panel C carries the canonical request and rich result into `request.json` and `result.json`, binds both into `receipt.json`, and enters verification. Solid arrows encode data dependency; the dotted sequence records atomic write order; dashed paths mark rejection or a retained warning. The x-axis is left-to-right execution within rows; rows order panels and verification levels. The estimand is validation, artifact, and solver state; the unit is one categorical software state per invocation. No sampling uncertainty or independent replication unit applies. Exit 1 retains non-nominal artifacts, and a mismatch reports its exact finding. Receipt integrity, source equivalence, and nominal health do not establish calibration, domain suitability, scientific validity, downstream decision correctness, or acceptance.](../../output/figures/application_integrity_flow.png){#fig:application-integrity-flow data-slide-manifest="../output/figures/application_integrity_flow.slides.json" width=95%}

## Environment and configuration fingerprint {#sec:repro-environment}

The source of the toolchain fields in [@tbl:repro_env] depends on the
validation status reported in [@sec:repro-tests]. In a draft or provisional
manuscript, Python, NumPy, SciPy and platform describe the hydration environment.
Only final hydration obtains them from the successful full test-and-coverage
receipt. That receipt binds the source, tests, manuscript, source-owned
documentation, release metadata, ISC tree, dependency lock and fresh analysis
receipt. It rejects changes to those inputs during the suite.

The PyTorch field comes from the optional MLP report when available. The
configuration hash identifies the configuration used for hydration. Readers
can compare it alongside the seed and software versions when reproducing a run.

| Field | Value |
|---|---|
| Python | {{PYTHON_VERSION}} |
| NumPy | {{NUMPY_VERSION}} |
| SciPy | {{SCIPY_VERSION}} |
| PyTorch (MLP complement) | {{PYTORCH_VERSION}} |
| Platform | {{PLATFORM}} |
| Config hash (SHA-256, first 16) | {{CONFIG_HASH}} |
| Reproducible build epoch (UTC) | {{GENERATION_TIMESTAMP}} |

: Software and configuration fingerprint for the hydrated manuscript. The build epoch is derived from `SOURCE_DATE_EPOCH`; an unreleased build records an explicit omitted sentinel rather than wall-clock time. {#tbl:repro_env}

## Reader-surface accessibility boundary {#sec:repro-accessibility}

The validated HTML manuscript is the canonical accessibility-enhanced reading
surface. Its source gate requires a page language and title, a skip link and
main landmark, non-empty image alternatives, figure captions, labelled
full-size links, unique identifiers, resolved references, and present local
assets on every generated page.

These deterministic checks are not a claim of
WCAG conformance: alternative-text quality, contrast, keyboard behavior,
reading order, reflow, mathematics, and assistive-technology behavior still
require manual review.

The combined manuscript PDF is generated through the source-controlled
LuaLaTeX/tagpdf path and is released only when `pdfinfo` reports `Tagged: yes`,
qpdf exposes a non-empty `/Lang` and `StructTreeRoot`, and the source-bound
language check passes.

Some Poppler builds omit the language line from
`pdfinfo` even when `/Lang` is present. The
separate slide PDFs are checked structurally, textually, through renderer logs
during the producing run, and by raster inspection, but do not inherit the
manuscript tagging status. Renderer logs are retained with the external
verification evidence rather than the public source tree because they contain
environment-local timestamps and paths.

Tagged structure is not PDF/UA
conformance: a PDF/UA claim
requires a dedicated conformance report plus screen-reader and reading-order
review; `qpdf` structure checks and successful text extraction alone are
insufficient.

## Test and coverage evidence for the claim surface {#sec:repro-tests}

**Acceptance checklist.** The source checklist marks {{ISC_PASSED}} of
{{ISC_TOTAL}} criteria complete.

**Project test suite.** {{TEST_EVIDENCE_SENTENCE}} The project no-mocks
policy remains a separately executable source contract.

**Coverage.** {{COVERAGE_EVIDENCE_SENTENCE}} The project requires at least
{{COVERAGE_GATE_PERCENT}}% combined line and branch coverage on `src/`.

To run the complete suite from a clean checkout, provision the pinned GNN
runtime and export `GNN_ROOT`, `GNN_PARSER_DEPENDENCIES`, `GNN_PYTHON` and
`GNN_BACKEND_LOCK` from its environment file. The full profile runs both
native and GNN tests. The hosted checks must pass for the exact reviewed
commit before public integration. Keep local and hosted results separate.

```bash
uv run --locked --extra dev pytest tests/ \
  --validation-profile=full --cov=src \
  --cov-fail-under={{COVERAGE_GATE_PERCENT}}
```

For a release-facing hydration, use the receipt-producing wrapper after any
required provisional pre-test render, then rerun hydration without its
provisional flag:

```bash
uv run --locked --extra dev python scripts/validate_test_coverage.py
uv run --locked python scripts/\
z_generate_manuscript_variables.py
```

## Artifact inventory for figures, data, and reports {#sec:repro-artifacts}

| Category | Count |
|---|---|
| Figures | {{ARTIFACT_FIGURES}} |
| Data files | {{ARTIFACT_DATA_FILES}} |
| Reports | {{ARTIFACT_REPORTS}} |
| Total | {{ARTIFACT_TOTAL}} |

: Top-level generated files in `output/figures`, `output/data`, and
`output/reports` at token-hydration time. The generated release manifest is the
source of truth for the larger recursive publication bundle. Artifacts are
regenerable reviewer snapshots and must not be hand-edited.
{#tbl:repro_artifacts}

The top-level artifact counts in [@tbl:repro_artifacts] complement the recursive,
checksum-bearing release manifest.
