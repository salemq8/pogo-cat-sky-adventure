#!/bin/bash
# remake.sh [part...]  -> sculpt the named parts (or none), then topology, face, weights, uv, paint, rig and fbx
cd /e/PogoCat/Source_Art/Omar; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; declare -A N=([head]=5200 [hair]=7600 [hoodie]=4400 [trousers]=1900 [hand]=1500 [sneaker]=1500)
[ $# -gt 0 ] && nice -n 10 py -3.12 omar_shape.py "$@"; for p in "$@"; do nice -n 10 "$BL" -b --python quad.py -- $p ${N[$p]} > build/quad_$p.log 2>&1 & done; wait; grep -h -E "QUAD|FAILED|Error" build/quad_*.log
nice -n 10 py -3.12 omar_face.py | cut -c1-120 && py -3.12 omar_model.py && nice -n 10 "$BL" -b --python omar_uv.py 2>&1 | grep -E "Error|line|head"
[ "$NOBUILD" ] || ./build.sh
