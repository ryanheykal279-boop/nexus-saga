#!/bin/bash
set -eu
cd "$(dirname "$0")"
lab=$(mktemp -d)
trap 'rm -rf "$lab"' EXIT
mkdir "$lab/models"
cp ../../0035/mobile/{project.godot,lab.gd,hana.gdshader,face.png,cloth.png} "$lab/"
cp models/*.glb "$lab/models/"
cp ./*.gd "$lab/"
godot --headless --path "$lab" --script res://test.gd --quit-after 3
