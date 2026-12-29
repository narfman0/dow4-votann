#!/bin/bash
# clean headless Blender: b.sh <script.py> -- args; THREADS (default 6)
for v in BOX STEP SPAN CZ COLS KITS THREADS; do [ -n "${!v}" ] && E+=("$v=${!v}"); done
exec env -i HOME=$HOME PATH=/usr/bin:/bin XDG_RUNTIME_DIR=/run/user/$(id -u) "${E[@]}" nice -n 19 ~/.cache/campaign-shots/blender-5.3.1-linux-x64/blender -b --factory-startup -t ${THREADS:-6} -P "$@" 2>&1 | grep -E '^PART|Error|line [0-9]+|Traceback'
