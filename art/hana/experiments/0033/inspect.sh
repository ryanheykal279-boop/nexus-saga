#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
for file in "$@"; do
    blender -b -t 4 --factory-startup --disable-autoexec "$file" --python-exit-code 1 --python src/inspect_lab.py
done
