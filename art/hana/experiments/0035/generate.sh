#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
hero=$1
shift
for tier in "$@"; do
    file="$hero/$tier.blend"
    if [ ! -e "$file" ]; then
        blender -b -t 4 --factory-startup --disable-autoexec "../0034/${hero}_0034.blend" --python-exit-code 1 -P lod.py -- "$tier"
        blender -b -t 4 --factory-startup --disable-autoexec "$file" --python-exit-code 1 -P clean.py
    fi
    blender -b -t 4 --factory-startup --disable-autoexec "$file" --python-exit-code 1 -P inspect_lod.py
done
