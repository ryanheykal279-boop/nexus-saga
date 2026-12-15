#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
lab=$(mktemp -d)
trap 'rm -rf "$lab"' EXIT
export XDG_CONFIG_HOME="$lab/config" XDG_DATA_HOME="$lab/data" XDG_CACHE_HOME="$lab/cache"
mkdir "$lab/models"
base=../../0035/mobile
cp "$base"/{project.godot,lab.gd,hana.gdshader,face.png,cloth.png} ../002/expression_controller.gd lod.cfg lod.gd demo.gd demo.tscn "$lab/"
cp "$base"/models/mechanic_{high,medium}.glb ../002/models/mechanic_showcase.glb ../003/mechanic_low.glb "$lab/models/"
if [[ ${1:-} == preview ]]; then
    godot --path "$lab" res://demo.tscn
else
    godot --headless --path "$lab" res://demo.tscn --quit-after 5 -- --verify 2>&1 | tee "$lab/log"
    if grep -q 'ERROR:' "$lab/log"; then exit 1; fi
    grep -q '^PASS 004' "$lab/log"
fi
