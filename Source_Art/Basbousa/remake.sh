#!/bin/bash
# remake.sh [head] [body] -> whole chain after a change of shape
cd /e/PogoCat/Source_Art/Basbousa; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; set -e
nice -n 10 py -3.12 bas_shape.py "$@"; for p in "$@"; do nice -n 10 "$BL" -b --python quad.py -- $p $([ $p = head ] && echo 5200 || echo 6200) > build/q_$p.log 2>&1 & done; wait
py -3.12 bas_face.py; py -3.12 bas_model.py; nice -n 10 "$BL" -b --python bas_uv.py > build/uv.log 2>&1; nice -n 10 py -3.12 bas_paint.py; ./make.sh
