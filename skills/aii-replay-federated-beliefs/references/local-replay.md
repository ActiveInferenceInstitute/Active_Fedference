# Fedference aggregation and transcript replay

```sh
uv sync --locked
uv run --locked python examples/02_compare_aggregation_methods.py

FED_RUN="$(mktemp -d)"
uv run --locked python examples/03_federation_boundaries.py --output-dir "$FED_RUN/round"
uv run --locked fedference replay --replay "$FED_RUN/round/replay.json" \
  --beliefs "$FED_RUN/round/beliefs.json" --consensus "$FED_RUN/round/consensus.json" \
  --json --require-nominal-solver
```

1. Compare the naive, robust, and variational outputs with the documented normalized consensus vectors. Explain why normalized weight diagnostics may differ from the coefficients supplied to the log pool.
2. Check the implemented zero-robustness identity. The robust rule and the variational rule with the specified entropy weight both reduce to the project's categorical log pool.
3. Check that the direct, spawned-process, and loopback adapters agree with the canonical aggregate. Explain why the direct per-recipient result omits its own broadcast.
4. Check the replay result has `integrity_valid` and `nominal_solver` true with empty findings. Retain the configuration, input and transcript hashes, and the solver result.

## Compare with the retained check

The catalogue receipt `fedference` at source revision `9480527e5b412264bfb84281f1cca21a0defe376` reports bit-identical direct, process, and loopback results against the same categorical reference. The replay reported `integrity_valid: true`, `nominal_solver: true`, and `findings: []`. Record each separately. Use the recorded vectors only after confirming configuration and fixture identities. A mismatched adapter or solver result warrants a separate finding, with its own input and environment.

The receipt lists rounded method vectors in their common categorical order.

| Method | Consensus displayed to six decimals |
| --- | --- |
| Naive | `[0.750000, 0.107143, 0.142857]` |
| Robust | `[0.818356, 0.147523, 0.034121]` |
| Variational | `[0.416799, 0.309848, 0.273353]` |

These values describe the three rules. Use the unrounded arrays from the same configuration to check the zero-robustness identity and transport equality. For a discrepancy, preserve both configurations and identify the first differing adapter, coordinate, or replay finding.

## Tell label alignment from transport parity

Record the ordered support at both the input and aggregate. Replay a synthetic observation after intentionally permuting one sender’s labels and values together. Check alignment by label or expect a typed mismatch according to the selected API. An equal rounded aggregate establishes neither bitwise transport parity nor a correct mapping of the source labels.

## Compare the inputs before comparing recipient results

List each contributing belief once, with its sender, ordered probability support, and whether the receiving participant contributes to its own result. For the fixture that excludes a recipient's broadcast, use the smaller contributor set for that recipient's reference calculation. Pass transport parity only across adapters with the same participants and configuration. An equal result from different participant sets calls for a separate aggregation observation.
