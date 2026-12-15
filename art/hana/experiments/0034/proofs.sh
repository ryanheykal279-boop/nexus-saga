#!/usr/bin/env bash
# Supplemental views only. Earlier controls, D and E are reused in plates.sh.
set -euo pipefail
cd -- "$(dirname -- "$0")"
blender -b -t 3 --factory-startup --disable-autoexec mechanic_0034.blend --python-exit-code 1 --python src/expressions_review.py
for style in B C; do
    for variant in mechanic masked; do
        target="renders/0033-$style"
        if [[ ! -e $target/$variant-front.png ]]; then
            blender -b -t 3 --factory-startup --disable-autoexec "../0033/$style/$variant.blend" --python-exit-code 1 \
                --python ../../src/studio.py -- "$variant" --reopen --views front --height 1440 --samples 8 --output "$target"
        fi
    done
done
