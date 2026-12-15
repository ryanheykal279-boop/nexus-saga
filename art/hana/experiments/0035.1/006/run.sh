#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
lab=$(mktemp -d)
trap 'rm -rf "$lab"' EXIT
export XDG_CONFIG_HOME="$lab/config" XDG_DATA_HOME="$lab/data" XDG_CACHE_HOME="$lab/cache"
mkdir "$lab/models"
base=../../0035/mobile
cp "$base"/{project.godot,lab.gd,hana.gdshader,face.png,cloth.png} ../002/expression_controller.gd ../004/lod.gd ../005/{demo.gd,lod.cfg,lod_v02.gd,shared_cache.gd} *.gd "$lab/"
cp "$base"/models/{mechanic_high,mechanic_medium,masked_low,masked_medium,masked_high}.glb ../003/mechanic_low.glb "$lab/models/"
sed 's/demo.gd/check.gd/' ../004/demo.tscn >"$lab/check.tscn"
touch "$lab/test-copy"
godot --headless --path "$lab" res://check.tscn --quit-after 120 2>&1 | tee "$lab/log"
if grep -q 'ERROR:' "$lab/log"; then exit 1; fi
grep -q '^PASS 006' "$lab/log"
