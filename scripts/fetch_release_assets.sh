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
# Both GNU and macOS accept an explicit stdin operand. macOS rejects
# --status and can return success for a malformed checksum line.
verify_asset() {
  printf '%s  %s\n' "$1" "$2" | sha256sum -c - >/dev/null
}

tail -n +2 release-manifest.tsv | grep -E -- "${1:-.}" | while IFS=$'\t' read -r asset bytes sha path; do
  if [[ ! $sha =~ ^[0-9a-f]{64}$ ]]; then
    echo "invalid SHA-256 in manifest: $asset" >&2
    exit 1
  fi
  if [ -f "$path" ] && verify_asset "$sha" "$path"; then continue; fi
  mkdir -p "$(dirname "$path")"
  curl -fsSL --retry 3 -o "$path.part" "$base/$asset"
  verify_asset "$sha" "$path.part" || { echo "checksum mismatch: $asset" >&2; rm -f "$path.part"; exit 1; }
  mv "$path.part" "$path"; echo "fetched $path ($bytes bytes)"
done
