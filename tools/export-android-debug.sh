#!/usr/bin/env bash
set -euo pipefail

if [[ $# -ne 3 ]]; then
    echo "Usage: bash tools/export-android-debug.sh PROJECT_DIR PRESET OUTPUT.apk" >&2
    exit 2
fi

project_dir=$(realpath "$1")
preset=$2
output=$(realpath -m "$3")
if [[ ! -f "$project_dir/project.godot" || ! -f "$project_dir/export_presets.cfg" ]]; then
    echo "Missing project.godot or export_presets.cfg." >&2
    exit 2
fi
if [[ "$output" != *.apk || -e "$output" || -e "$(dirname "$output")/SHA256SUMS" || -e "$(dirname "$output")/verification.txt" ]]; then
    echo "Choose a new .apk output path to avoid overwriting an APK or checksum." >&2
    exit 2
fi

: "${ANDROID_HOME:?Set ANDROID_HOME to the installed Android SDK.}"
java_bin=$(realpath "$(command -v java)")
export JAVA_HOME=${JAVA_HOME:-${java_bin%/bin/java}}
godot_bin=${GODOT_BIN:-godot}
apksigner="$ANDROID_HOME/build-tools/36.0.0/apksigner"
test -x "$apksigner"
test -x "$JAVA_HOME/bin/keytool"

# Keep build settings and any generated debug key outside the project.
export XDG_DATA_HOME=${XDG_DATA_HOME:-$HOME/.local/share}
settings_root=$(mktemp -d)
trap 'rm -rf -- "$settings_root"' EXIT
export XDG_CONFIG_HOME="$settings_root/config"
export XDG_CACHE_HOME="$settings_root/cache"
mkdir -p "$XDG_CONFIG_HOME/godot" "$XDG_CACHE_HOME" "$(dirname "$output")"

python3 - <<'PY'
import json
import os
from pathlib import Path
import shutil

settings = {
    "export/android/android_sdk_path": os.environ["ANDROID_HOME"],
    "export/android/java_sdk_path": os.environ["JAVA_HOME"],
}
if blender := shutil.which("blender"):
    settings["filesystem/import/blender/blender_path"] = blender
settings_file = Path(os.environ["XDG_CONFIG_HOME"]) / "godot/editor_settings-4.7.tres"
with settings_file.open("w", encoding="utf-8") as file:
    file.write('[gd_resource type="EditorSettings" format=3]\n\n[resource]\n')
    for name, value in settings.items():
        file.write(f"{name} = {json.dumps(value, ensure_ascii=False)}\n")
PY

# Some Godot import failures only appear on stderr, even with a zero exit code.
run_godot() {
    "$godot_bin" --headless --path "$project_dir" "$@" 2>&1 | tee "$settings_root/godot.log"
    if grep -Eq '^(SCRIPT )?ERROR:' "$settings_root/godot.log"; then
        echo "Godot reported an error" >&2
        exit 1
    fi
}

run_godot --editor --import
report=$(dirname "$output")/verification.txt
"$godot_bin" --version > "$settings_root/report"
for suite in combat arena; do
    run_godot --script "res://tests/$suite.gd"
    grep -E '^[[:alpha:]]+: [1-9][0-9]*/[1-9][0-9]* passed$' "$settings_root/godot.log" >> "$settings_root/report"
done
run_godot --export-debug "$preset" "$output"
test -s "$output"
"$apksigner" verify --verbose "$output" >> "$settings_root/report"
python3 - "$output" >> "$settings_root/report" <<'PY'
from sys import argv
from zipfile import ZipFile

with ZipFile(argv[1]) as apk:
    corrupt = apk.testzip()
    if corrupt:
        raise SystemExit(f"APK CRC error: {corrupt}")
    for member in ("AndroidManifest.xml", "classes.dex", "lib/arm64-v8a/libgodot_android.so",
                   "assets/project.binary"):
        if not apk.getinfo(member).file_size:
            raise SystemExit(f"Empty file in APK: {member}")
        print(f"OK: {member}")
PY
cp "$settings_root/report" "$report"
cat "$report"
(
    cd "$(dirname "$output")"
    sha256sum "$(basename "$output")" > SHA256SUMS
    sha256sum --check SHA256SUMS
)
