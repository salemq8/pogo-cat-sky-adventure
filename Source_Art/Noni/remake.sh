#!/bin/bash
# remake.sh [head] [body]  -> new shape (when named), then face, weights, UV, cloth, paint, build
cd /e/PogoCat/Source_Art/Noni; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; set -e
if [ -n "$1" ]; then nice -n 10 py -3.12 noni_shape.py "$@"; for p in "$@"; do nice -n 10 "$BL" -b --python quad.py -- $p $([ $p = head ] && echo 7400 || echo 6600) > build/q_$p.log 2>&1 & done; wait; grep -h QUAD build/q_*.log; fi
py -3.12 noni_face.py; py -3.12 noni_model.py; nice -n 10 "$BL" -b --python noni_uv.py > build/uv.log 2>&1; (nice -n 10 py -3.12 noni_wear.py & nice -n 10 py -3.12 noni_paint.py & wait); ./make.sh
