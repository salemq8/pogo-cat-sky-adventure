#!/bin/bash
# clay.sh -> sheet of clay views
cd /e/PogoCat/Source_Art/Basbousa; F=(); for v in f q s b hf hq hs hb; do f="E:/PogoCat/Source_Art/Basbousa/build/clay_$v.png"; F+=("$f"); nice -n 15 "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --python look_raw.py -- $v "$f" > build/clay_$v.log 2>&1 & done; wait
py -3.12 /e/PogoCat/Tools/sheet.py "$(cygpath -m "${SCRATCH:-/tmp}")/clay.png" 4 480 "${F[@]}"
