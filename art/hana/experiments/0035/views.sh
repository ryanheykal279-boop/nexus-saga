#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
hero=$1
shift
for file in "../0034/${hero}_0034.blend" "$hero"/{showcase,high,medium,low}.blend; do
    blender -b -t 4 --factory-startup --disable-autoexec "$file" --python-exit-code 1 -P views.py -- "$@"
done
