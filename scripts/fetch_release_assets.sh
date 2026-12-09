#!/usr/bin/env bash
# fetch_release_assets.sh — download the immutable historical manuscript PDFs (Zenodo releases
# v0.1.0–v1.1.0) from the `historical-manuscripts-v1` GitHub release into the repository root
# (gitignored on main), checking each SHA-256 against release-manifest.tsv. The same digests
# are sealed in docs/reference/historical-release-pdfs.json.
#   scripts/fetch_release_assets.sh            all files (about 61 MB)
#   scripts/fetch_release_assets.sh <pattern>  only paths matching a grep -E pattern, e.g. v1.1.0
set -euo pipefail
cd "$(dirname "$0")/.."
base=https://github.com/ActiveInferenceInstitute/Active_Fedference/releases/download/historical-manuscripts-v1
tail -n +2 release-manifest.tsv | grep -E -- "${1:-.}" | while IFS=$'\t' read -r asset bytes sha path; do
  if [ -f "$path" ] && echo "$sha  $path" | sha256sum -c --status; then continue; fi
  mkdir -p "$(dirname "$path")"
  curl -fsSL --retry 3 -o "$path.part" "$base/$asset"
  echo "$sha  $path.part" | sha256sum -c --status || { echo "checksum mismatch: $asset" >&2; rm -f "$path.part"; exit 1; }
  mv "$path.part" "$path"; echo "fetched $path ($bytes bytes)"
done
