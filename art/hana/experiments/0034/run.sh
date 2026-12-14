#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
case "$1" in
    masked|mechanic) file="../../models/refined/$1.blend" ;;
    masked_0034|mechanic_0034) file="$1.blend" ;;
    *) exit 2 ;;
esac
shift
blender -b -t 4 --factory-startup --disable-autoexec "$file" --python-exit-code 1 --python src/build.py -- "$@"
