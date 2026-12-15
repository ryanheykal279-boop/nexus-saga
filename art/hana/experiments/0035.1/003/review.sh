#!/bin/bash
set -eu
cd "$(dirname "$0")"
lab=$(mktemp -d)
trap 'rm -rf "$lab"' EXIT
mkdir "$lab/models" "$lab/images"
base=../../0035/mobile
cp "$base"/{project.godot,lab.gd,hana.gdshader,face.png,cloth.png} compare.gd "$lab/"
printf '[gd_scene format=3]\n[ext_resource type="Script" path="res://compare.gd" id="1"]\n[node name="Comparison" type="Node3D"]\nscript = ExtResource("1")\n' > "$lab/lab.tscn"
for level in showcase low; do
    cp "$base/models/mechanic_$level.glb" "$lab/models/${level}_old.glb"
    cp "../002/models/mechanic_$level.glb" "$lab/models/${level}_002.glb"
done
cp mechanic_low.glb "$lab/models/low_003.glb"
XDG_DATA_HOME="$lab" godot --path "$lab" --resolution 320x320 --audio-driver Dummy --quit-after 60 -- "$lab/images"
python3 sheet.py "$lab/images"
