# `src/manuscript_vars/` — manuscript token generation

Deterministic `{{TOKEN}}` production and Markdown hydration for the manuscript.
Every numeric value in prose resolves through this package; nothing is
hardcoded in a section.

## Modules

| Module | Role |
| --- | --- |
| `generate.py` | Builds the token map from analysis reports and configuration. |
| `loaders.py` | Reads the validated report/config inputs. |
| `tokens.py` | Token groups and formatting rules. |
| `render.py` | Hydrates a manuscript tree from the token map. |

## Configured cover

With `paper.cover` enabled, provide a nonempty `alt` and a relative `image`
path to a PNG within `docs/manuscript/`. The renderer reads the same path
under `output/manuscript/`. Hydration checks the PNG chunks and decodes the
pixels after token substitution, then copies the original bytes. A missing,
malformed or symlinked cover stops the transaction before the previous
manuscript is replaced. Coverless manuscripts need no placeholder.
The hydration receipt hashes both source and staged PNG files.

## Pipeline

`generate_variables()` reads the analysis JSON reports and
`docs/manuscript/config.yaml`. The CLI uses `persist_variables=True` to save
`output/data/manuscript_variables.json` only after staging succeeds. If saving
the variables fails, it restores the previous manuscript. This rollback
covers ordinary write failures, without guaranteeing crash recovery.
Final non-draft hydration derives `ISC_TOTAL`/`ISC_PASSED` from `ISA.md` and
loads `TEST_COUNT`, `COVERAGE_PERCENT` and core environment tokens from the
fresh test-coverage receipt. Final hydration never re-collects the test suite.
Use `TEST_EVIDENCE_SENTENCE` and `COVERAGE_EVIDENCE_SENTENCE` for these claims
in the manuscript. They mark preview results unverified even if diagnostic
fields contain a local count or a coverage value. `COVERAGE_GATE_PERCENT` is
the project minimum in every mode.

`manuscript_vars.render.render_manuscript_tree()` substitutes the tokens into
the Markdown sections. The label registry is
[`../../manuscript/SYNTAX.md`](../../docs/manuscript/SYNTAX.md); the rules are in
[`../../docs/manuscript/tokens-and-labels.md`](../../docs/manuscript/guides/tokens-and-labels.md).

## Check it

```bash
uv run --locked --extra dev pytest tests/test_manuscript_variables.py \
  tests/test_token_provenance.py tests/test_token_tables.py \
  tests/test_token_sourcing.py -q
```

Parent contract: [../AGENTS.md](../AGENTS.md).
