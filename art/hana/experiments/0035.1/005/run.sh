#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
lab=$(mktemp -d)
trap 'rm -rf "$lab"' EXIT
export XDG_CONFIG_HOME="$lab/config" XDG_DATA_HOME="$lab/data" XDG_CACHE_HOME="$lab/cache"
mkdir "$lab/models"
base=../../0035/mobile
cp "$base"/{project.godot,lab.gd,hana.gdshader,face.png,cloth.png} ../002/expression_controller.gd lod.cfg ../004/lod.gd ../004/demo.tscn *.gd "$lab/"
cp "$base"/models/mechanic_{high,medium}.glb ../002/models/mechanic_showcase.glb ../003/mechanic_low.glb "$lab/models/"
cp "$base"/models/masked_*.glb "$lab/models/"
if [[ ${1:-} == preview ]]; then
    godot --path "$lab" res://demo.tscn
elif [[ ${1:-} == shots ]]; then
    godot --path "$lab" --resolution 480x320 --audio-driver Dummy res://demo.tscn -- --shots "$PWD"
else
    godot --headless --path "$lab" res://demo.tscn --quit-after 5 -- --verify 2>&1 | tee "$lab/log"
    if grep -q 'ERROR:' "$lab/log"; then exit 1; fi
    grep -q '^PASS 005' "$lab/log"
fi
