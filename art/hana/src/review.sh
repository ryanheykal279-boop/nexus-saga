#!/usr/bin/env bash
# Run in a clean checkout or pass a new output directory.
set -euo pipefail
cd "$(dirname "$0")/.."
out=${1:-review/refined}
mode=${2:-all}
case "$mode" in all|proof|plates) ;; *) exit 2 ;; esac
mkdir -p "$out/control"
temp=$(mktemp -d)
trap 'rm -rf -- "$temp"' EXIT
export XDG_CACHE_HOME="$temp/cache" BLENDER_USER_RESOURCES="$temp/blender"
blender_run() {
  local file=$1 script=$2
  shift 2
  blender -t 4 -b --factory-startup --disable-autoexec "$file" --python-exit-code 1 --python "$script" -- "$@"
}
for v in mechanic masked; do
  file="models/refined/$v.blend"
  render() {
    local height=$1 samples=$2
    shift 2
    blender_run "$file" src/studio.py "$v" --reopen --output "$out" --height "$height" --samples "$samples" --views "$@"
  }
  if [[ $mode == all ]]; then
    blender_run "models/$v.blend" src/audit.py --out "$out/control/$v.json" --baseline
    blender_run "$file" src/audit.py --out "$out/$v.json"
    render 1440 10 front three_quarter left right back
    render 1280 14 portrait beauty
    render 1680 14 showcase
    render 2160 10 wireframe
  fi
  if [[ $mode != plates ]]; then
    blender_run "models/$v.blend" src/proof.py clay "$out/control/a1"
    blender_run "$file" src/proof.py clay "$out/control/refined"
  fi
done
if [[ $mode != plates ]]; then
  blender_run models/refined/mechanic.blend src/proof.py expressions "$out/expressions"
fi
if [[ $mode == proof ]]; then exit 0; fi
# Layout only. Keep every source render intact, including the A1 PNGs.
for v in mechanic masked; do
  for view in front portrait clay; do
    size=614x960
    before="review/a1/$v-$view.png"
    after="$out/$v-$view.png"
    if [[ $view == portrait ]]; then size=960x960; fi
    if [[ $view == clay ]]; then
      before="$out/control/a1/$v.png"
      after="$out/control/refined/$v.png"
    fi
    montage -font DejaVu-Sans -pointsize 22 -fill '#efce9a' -background '#231e30' \
      -label 'A1    /    003.1' "$before" -label 'REFINED    /    003.2' "$after" \
      -tile 2x1 -geometry "$size+2+8" -quality 95 "$out/$v-compare-$view.jpg"
  done
done
montage -font DejaVu-Sans -pointsize 18 -fill '#efce9a' -background '#231e30' \
  -label '%t' "$out"/expressions/{Basis,Focused,Determined,Calm,Blink,Mouth}.png \
  -tile 3x2 -geometry 448x448+2+6 -quality 94 "$out/expressions.jpg"
