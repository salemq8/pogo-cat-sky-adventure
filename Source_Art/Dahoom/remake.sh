#!/bin/bash
# remake.sh [from]: head | model | uv | paint  -> everything after that step again (independent parts side by side)
cd /e/PogoCat/Source_Art/Dahoom; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2; P="nice -n 10 py -3.12"
case "$1" in head|hair) $P dah_hair.py;;& head) $P dah_shape.py head && ./quad.sh head && $P dah_face.py;;& head|hair|model) $P dah_model.py || exit 1;;& head|hair|model|uv) nice -n 10 "$BL" -b --python dah_uv.py 2>&1 | grep -E "Error|error|line|px/m|locks"; for g in Body Head; do nice -n 10 "$BL" -b --python dah_ao.py -- $g 2>&1 | grep -E "Error|error" & done; wait;;& *) for x in head eyes body; do [ -f dah_paint_$x.py ] && $P dah_paint_$x.py & done; wait;; esac
