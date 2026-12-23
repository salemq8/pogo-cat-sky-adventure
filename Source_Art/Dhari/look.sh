#!/bin/bash
# look.sh name view... -> clay sheet of the raw sculpt
cd /e/PogoCat/Source_Art/Dhari; O=$1; shift; F=(); for v in "$@"; do f="E:/PogoCat/Source_Art/Dhari/build/raw_$v.png"; F+=("$f"); nice -n 15 "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --python look_raw.py -- $v "$f" > build/raw_$v.log 2>&1 & done; wait
py -3.12 /e/PogoCat/Tools/sheet.py "$(cygpath -m "${SCRATCH:-/tmp}")/$O.png" 4 480 "${F[@]}"
