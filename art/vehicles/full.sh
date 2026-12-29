#!/bin/bash
# full.sh <model>...: full bake, check of the file, picture sheet, copy to out/, into the pack
cd "$(dirname "$0")/.."; export KITS=${KITS:-$HOME/.cache/votann} THREADS=${THREADS:-6}
for m in "$@"; do
    bash vehicles/b.sh vehicles/vehicle.py -- $m | grep -E 'colour|clip|done|rror|line' || exit 1
    cp $KITS/veh/$m.glb $KITS/veh/$m.share.npy $KITS/out/ && /usr/bin/python3 install.py $m || exit 1
    /usr/bin/python3 vehicles/check.py $KITS/out/$m.glb
done
