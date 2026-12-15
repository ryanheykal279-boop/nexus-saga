#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
mkdir -p mobile/models
for v in mechanic masked; do
    for t in showcase high medium low; do
        blender -b -t 4 --factory-startup --disable-autoexec "$v/$t.blend" --python-exit-code 1 -P export.py -- "$tmp"
    done
done
rm -f "$tmp/cloth.npy"
rmdir "$tmp"
