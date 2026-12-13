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
    echo "The original Godot project and its export_presets.cfg are required." >&2
    exit 2
fi
if [[ "$output" != *.apk || -e "$output" || -e "$(dirname "$output")/SHA256SUMS" ]]; then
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

"$godot_bin" --headless --path "$project_dir" --editor --import
"$godot_bin" --headless --path "$project_dir" --export-debug "$preset" "$output"
test -s "$output"
"$apksigner" verify "$output"
(
    cd "$(dirname "$output")"
    sha256sum "$(basename "$output")" > SHA256SUMS
)
