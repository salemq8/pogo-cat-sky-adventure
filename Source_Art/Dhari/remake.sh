#!/bin/bash
# remake.sh [part...]  -> sculpt the named parts (or none), then topology, face, weights, uv, paint, rig and fbx
cd /e/PogoCat/Source_Art/Dhari; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; declare -A N=([head]=5200 [hair]=9000 [beard]=7600 [tee]=3000 [trousers]=1900 [hand]=1900 [sneaker]=1500)
[ $# -gt 0 ] && nice -n 10 py -3.12 dhari_shape.py "$@"; for p in "$@"; do nice -n 10 "$BL" -b --python quad.py -- $p ${N[$p]} > build/quad_$p.log 2>&1 & done; wait; grep -h -E "QUAD|FAILED|Error" build/quad_*.log
nice -n 10 py -3.12 dhari_face.py | cut -c1-120 && py -3.12 dhari_model.py && nice -n 10 "$BL" -b --python dhari_uv.py 2>&1 | grep -E "Error|line|head"
[ "$NOBUILD" ] || ./build.sh
