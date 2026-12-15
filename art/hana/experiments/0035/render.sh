#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
for hero in mechanic masked; do
    ./views.sh "$hero" renders 800 6 front portrait armour isometric
done
