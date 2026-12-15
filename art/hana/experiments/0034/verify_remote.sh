#!/usr/bin/env bash
# Run from a fresh clone. Re-open both models in a temporary folder.
set -euo pipefail
cd -- "$(dirname -- "$0")"
git rev-parse HEAD
git fsck --no-dangling
(cd ../.. && sha256sum --check --quiet SHA256SUMS && wc -l SHA256SUMS)
tmp=$(mktemp -d)
trap 'rm -f "$tmp"/{mechanic,masked}_0034.{blend,json}; rmdir "$tmp"' EXIT
for v in mechanic masked; do
    cp "${v}_0034.blend" "$tmp/"
    ./check.sh "$tmp/${v}_0034.blend"
    cmp "${v}_0034.json" "$tmp/${v}_0034.json"
    sha256sum "${v}_0034.blend" "${v}_0034.json"
done
echo 'Both masters reopened and matched their audits.'
