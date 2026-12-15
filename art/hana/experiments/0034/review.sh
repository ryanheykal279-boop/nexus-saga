#!/usr/bin/env bash
# From the lab, render only missing views of saved Blender files.
set -euo pipefail
cd -- "$(dirname -- "$0")"
for variant in masked mechanic; do
    blender -b -t 4 --factory-startup --disable-autoexec "${variant}_0034.blend" --python-exit-code 1 --python src/review.py -- "$@"
done
