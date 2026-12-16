#!/bin/bash
set -euo pipefail
test "$(git branch --show-current)" = phase-004-marisa
work=experiments/002/work
name=$1
test ! -e "$work/$name.blend"
blender -b --factory-startup --disable-autoexec -t 4 --python-exit-code 1 -P src/002/build.py -- "$work/body4.npz" "$work/$name.blend"
blender -b --factory-startup --disable-autoexec -t 4 "$work/$name.blend" --python-exit-code 1 -P src/002/render.py -- "$work/$name" 640 20 "${@:2}" >"$work/$name.log" 2>&1 || { tail -30 "$work/$name.log";exit 1; }
grep -E 'Time: [0-9]|DONE' "$work/$name.log"
