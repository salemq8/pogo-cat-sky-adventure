#!/bin/bash
# quad.sh part... -> topology of the named parts, side by side
cd /e/PogoCat/Source_Art/Dahoom; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; declare -A N=([head]=9000 [sweater]=4200 [trousers]=2600 [hand]=2000 [open]=1700 [shoe]=2400)
for p in "$@"; do nice -n 10 "$BL" -b --python quad.py -- $p ${N[$p]} > build/quad_$p.log 2>&1 & done; wait; for p in "$@"; do grep -h -E "QUAD|VOLUME|FAILED|Error" build/quad_$p.log; done
