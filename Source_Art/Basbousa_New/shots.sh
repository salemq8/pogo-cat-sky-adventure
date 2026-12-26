#!/bin/bash
# shots.sh name "clip:frame:view[:Shape=1][:pogo]" ... -> contact sheet Tests/bas2/name.png; three Blender processes, several pictures each
cd /e/PogoCat/Source_Art/Basbousa_New; O=$1; shift; T=E:/PogoCat/Tests/bas2; n=$#; k=$(( (n+${PROCS:-1}-1)/${PROCS:-1} )); g=0
while [ $# -gt 0 ]; do g=$((g+1)); nice -n 12 "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b Basbousa.blend --python bas_render.py -- "$T/p_${O}_$g" "${@:1:$k}" > build/render_$g.log 2>&1 & shift $(( $#<k ? $# : k )); done; wait
F=(); for i in $(seq 1 $g); do F+=($(cd /e/PogoCat/Tests/bas2; ls p_${O}_${i}_[0-9][0-9].png | sort)); done; cd /e/PogoCat/Tests/bas2; py -3.12 /e/PogoCat/Tools/sheet.py $T/$O.png ${COLS:-4} ${W:-480} "${F[@]:0:$n}"; grep -hE "Error|Traceback" /e/PogoCat/Source_Art/Basbousa_New/build/render_*.log | sort -u
