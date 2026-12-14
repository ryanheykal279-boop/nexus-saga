#!/usr/bin/env bash
# Always write under a separate destination, never into the protected model folders.
set -euo pipefail
cd -- "$(dirname -- "$0")"
style=${1:?Expected control, A, B or C}
out=$(realpath -m "${2:-$PWD}")
case "$style" in control|A|B|C) ;; *) exit 2 ;; esac
mkdir -p "$out/$style"
blender_job() {
    blender -b -t 4 --factory-startup --disable-autoexec "$1" --python-exit-code 1 --python "$2" -- "${@:3}"
}
for variant in mechanic masked; do
    original="../../models/refined/$variant.blend"
    if [[ $style == control ]]; then
        blender_job "$original" ../../src/studio.py "$variant" --reopen --output "$out/control" \
            --height 1024 --samples 8 --views portrait close_turn profile
    else
        views=(front turn profile mirror rake bust)
        if [[ $variant == mechanic ]]; then views+=(bun); fi
        blender_job "$original" src/lab.py "$style" --out "$out" --save
        blender_job "$out/$style/$variant.blend" src/lab.py "$style" --out "$out" \
            --height 1024 --samples 8 --views "${views[@]}"
    fi
done
