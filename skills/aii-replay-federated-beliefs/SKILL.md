---
name: aii-replay-federated-beliefs
description: "Compare categorical belief aggregation in Active Fedference and verify agreement across direct, local process, and loopback round adapters with an offline replay receipt."
---


# Replay federated belief aggregation

Use the committed synthetic categorical example when asked how a change in aggregation method or local transport affects a result. Use the source's locked runtime and a fresh output directory. Keep real client data, remote participants, and production credentials outside this exercise. The Gaussian perception prerequisite illustrates how weighting changes a posterior. This exercise uses categorical vectors and distinguishes the rule's diagnostic weights from its effective log-pool coefficients.

## Procedure

1. Record categorical state order, each source's declared support, priors and supplied evidence, configuration and lockfile digests. Check that all vectors use the same support before interpreting a component.
2. Inspect each rule's finite, normalized consensus and report the effective log-pool coefficients alongside diagnostic weights. Run the zero-robustness controls under the documented configuration and check that their full arrays match the reference.
3. Compare direct, spawned-process, and loopback results against the same canonical aggregate. Verify configuration and input identities first. Report recipient-specific outputs separately when a recipient's own broadcast is deliberately excluded.
4. Replay the emitted transcript and inspect integrity, solver status, and findings independently. Preserve the artifacts and stop the parity claim at the first mismatching input, adapter, or replay check.

## First check

Use the synthetic round to compare the same canonical aggregate under direct, process and loopback adapters. Record both the support order and full array comparison. If the displayed means agree but the transcript replay reports a finding, keep the aggregate check and mark transcript integrity separately. For a recipient who excludes its own message, compare against the recipient's effective input set.

## Return a record

Return one row per method and one per adapter. Include the support labels, effective coefficients, consensus or digest, configuration and transcript digests, reference comparison and replay findings. State whether the method comparison or transport observation was inspected or executed. Limit the result to the fixture and its configured local boundaries.

## Choose a reference

- [Fedference aggregation and transcript replay](references/local-replay.md). Use the pinned commands and interpret transport parity and solver findings.

## Inputs

- Pinned public Active Fedference source checkout and default locked environment
- Categorical belief vectors with shared support
- New local output directory

## Expected outputs

- Consensus vectors and effective weight diagnostics
- Replay integrity result with solver status and transport scope

## Skill prerequisites

- aii-gaussian-perception

## Sources

- <https://github.com/ActiveInferenceInstitute/Active_Fedference/blob/9480527e5b412264bfb84281f1cca21a0defe376/examples/README.md>
- <https://github.com/ActiveInferenceInstitute/Active_Fedference/blob/9480527e5b412264bfb84281f1cca21a0defe376/examples/02_compare_aggregation_methods.py>
- <https://github.com/ActiveInferenceInstitute/Active_Fedference/blob/9480527e5b412264bfb84281f1cca21a0defe376/examples/03_federation_boundaries.py>
