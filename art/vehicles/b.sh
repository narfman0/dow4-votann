#!/bin/bash
# clean headless Blender: b.sh <script.py> -- args; THREADS (default 6). BLENDER = another program with the same arguments
# (blender_away.py of dow4-factions runs the job on another machine when that is free; its name in BLENDER_HOST or $KITS/host)
D=${KITS:-$HOME/.cache/votann}; B=${BLENDER:-$D/blender_away.py}; [ -x "$B" ] || B=$HOME/.cache/campaign-shots/blender-5.3.1-linux-x64/blender
[ -n "${BLENDER_HOST:-}" ] || { [ -f "$D/host" ] && BLENDER_HOST=$(cat "$D/host"); }
for v in NEAR BOX STEP SPAN CZ COLS KITS THREADS BLENDER_HOST; do [ -n "${!v:-}" ] && E+=("$v=${!v}"); done
exec env -i HOME=$HOME PATH=/usr/bin:/bin XDG_RUNTIME_DIR=/run/user/$(id -u) "${E[@]}" nice -n 19 taskset -c 0-3,5-15,17-23 "$B" -b --factory-startup -t ${THREADS:-6} -P "$(realpath "$1")" "${@:2}" 2>&1 | grep -E '^PART|^away|Error|line [0-9]+|Traceback'
