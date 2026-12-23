#!/bin/bash
# shots.sh name "clip frame view [shapes]" ... -> contact sheet; five Blender processes at a time, low priority
cd /e/PogoCat/Source_Art/Basbousa; O=$1; shift; i=0; F=()
for a in "$@"; do i=$((i+1)); f="E:/PogoCat/Source_Art/Basbousa/build/p_${O}_$i.png"; F+=("$f"); nice -n 15 "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b Basbousa.blend --python bas_render.py -- "$f" $a > build/render_$i.log 2>&1 & [ $((i%5)) = 0 ] && wait; done; wait
py -3.12 /e/PogoCat/Tools/sheet.py "$(cygpath -m "${SCRATCH:-/tmp}")/$O.png" ${COLS:-5} ${W:-400} "${F[@]}"
