#!/bin/bash
set -eu
cd "$(dirname "$0")"
lab=$(mktemp -d)
trap 'rm -rf "$lab"' EXIT
mkdir "$lab/models"
cp ../../0035/mobile/{project.godot,lab.gd,hana.gdshader,face.png,cloth.png} "$lab/"
cp models/*.glb "$lab/models/"
cp ./*.gd "$lab/"
XDG_DATA_HOME="$lab" godot --headless --path "$lab" --script res://test.gd --quit-after 3 2>&1 | tee "$lab/test.log"
if grep -q 'ERROR:' "$lab/test.log"; then exit 1; fi
grep -q 'PASS expression controller' "$lab/test.log"
grep -q 'PASS Hana GLB' "$lab/test.log"
