#!/bin/bash
# remake.sh [head] [body]  -> new shape (when named), then face, weights, UV, paint, build
cd /e/PogoCat/Source_Art/Basbousa_New; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; set -e
if [ -n "$1" ]; then nice -n 10 py -3.12 bas_shape.py "$@"; for p in "$@"; do for s in 1 2 3; do nice -n 10 "$BL" -b --python-exit-code 3 --python quad.py -- $p $([ $p = head ] && echo 10400 || echo 6800) $s > build/q_${p}_$s.log 2>&1 & done; wait; b=$(for s in 1 2 3; do echo "$(cat build/quad_${p}_s$s.txt) $s"; done | sort -g | head -1 | cut -d' ' -f2); cp build/quad_${p}_s$b.npz build/quad_$p.npz; grep -h QUAD build/q_${p}_?.log; echo "$p: seed $b"; done; fi
py -3.12 bas_face.py; py -3.12 bas_model.py; nice -n 10 "$BL" -b --python-exit-code 3 --python bas_uv.py > build/uv.log 2>&1; py -3.12 bas_uvfix.py; (py -3.12 uvcheck.py & nice -n 8 py -3.12 bas_paint.py & wait); bash make.sh
