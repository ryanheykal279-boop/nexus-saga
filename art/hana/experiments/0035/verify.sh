#!/usr/bin/env bash
# Run on the remote checkout with Blender 4.3.2, Python + NumPy and Godot 4.7.2.
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
git rev-parse HEAD
(cd ../.. && sha256sum --check --quiet SHA256SUMS && wc -l SHA256SUMS)
python3 verify_glb.py >"$tmp/glb.json"
cmp glb.json "$tmp/glb.json"
blender -b -t 4 --factory-startup --disable-autoexec --python-exit-code 1 -P quality.py -- "$tmp/quality.json"
cmp quality.json "$tmp/quality.json"
godot --path mobile --audio-driver Dummy --quit-after 90 -- --check >"$tmp/godot.log" 2>&1
cat "$tmp/godot.log"
grep -q CHECK_OK "$tmp/godot.log"
test "$(grep -c '^MODEL ' "$tmp/godot.log")" -eq 8
if grep -q ERROR "$tmp/godot.log"; then exit 1; fi
echo 'Verified: 8 Blender LODs, 8 GLBs, geometry and Godot rendering.'
