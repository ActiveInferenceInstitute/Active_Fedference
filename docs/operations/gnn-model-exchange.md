# GNN model exchange

Use this guide to export the canonical sentinel model and verify its numeric
exchange with Generalized Notation Notation (GNN). The
[numbered example](../../examples/README.md#6-exchange-the-canonical-sentinel-model-with-gnn)
uses the same `build_sentinel_world()` defaults as the native project.

## Select the source for the check

| Check | Authority |
| --- | --- |
| Released importer conformance and the external extraction example | [Importer pin](../../.github/gnn-pin.json) and [conformance contract](../../.github/GNN.md). The current pin is GNN v6.0.0. |
| Packaged parser manifests and offline IR caches | [Parser compatibility constants](../../src/fedference/gnn/_documents.py) and the source-bound caches under [`src/fedference/models/`](../../src/fedference/models/). Their parser source is independently qualified at GNN v5.1.0. |
| Scientific backend execution and the required GNN test shard | [Backend lock](../../src/fedference/config/gnn-backend-lock.json). It owns the checkout revision, file hashes, and dependency profiles used by the bootstrap. |

The importer check, cached parser evidence, and native backend qualification
each follow their own source. Use the
[repository gate arms](../reference/verification-commands.md#ci-gate-arms)
for `bootstrap`, `plan`, and `gnn`. Bootstrap uses the backend checkout and
the run uses the importer checkout separately.

## Export and verify the sentinel

Run from the Fedference root. Set `gnn_release` to a clean checkout of the
reviewed importer commit and `gnn_python` to an external CPython 3.12, 3.13 or
3.14 interpreter for GNN v6.0.0. The local exporter and verifier use the locked
Fedference environment. Its package metadata requires Python 3.11 or later.

```bash
gnn_release=/path/to/Generalized_Notation_Notation
gnn_python=/path/to/python3.12
expected=$(uv run --locked python -c 'import json; print(json.load(open(".github/gnn-pin.json"))["commit"])')
test "$(git -C "$gnn_release" rev-parse HEAD)" = "$expected" &&
test -z "$(git -C "$gnn_release" status --porcelain)" || exit 1
mkdir -p .tmp/gnn-exchange
uv run --locked python examples/06_gnn_sentinel.py --format gnn \
  > .tmp/gnn-exchange/sentinel.gnn.md
"$gnn_python" -B -I -S -c '
import sys
sys.path.insert(0, sys.argv[1])
from gnn.extract import extract_to_json
print(extract_to_json(sys.argv[2], on_error="raise", strict_validation=True))
' "$gnn_release/src" .tmp/gnn-exchange/sentinel.gnn.md \
  > .tmp/gnn-exchange/extracted.json
uv run --locked python examples/06_gnn_sentinel.py \
  --verify-extracted .tmp/gnn-exchange/extracted.json
```

Require `"extraction_verified": true`. The verifier rejects error envelopes,
incompatible schemas, wrong dimensions, missing matrices, changed values, and
transposed transitions. In particular, it checks
`B[next_state, previous_state, action]`, the `still/left/right` action order,
the log-preference values in `C`, and the one-dimensional exchange form of
the native `C` and `D` column vectors.

This receipt covers numeric exchange for the canonical single-factor,
single-modality sentinel. GNN inference execution, federation messages, FedGVI
site and cavity updates, and arbitrary model round trips require separate
evidence. The [repository review](../research/repository-review-2026-10-27.md)
records the earlier GNN v5.0.1 observation and broader adapter scopes.
