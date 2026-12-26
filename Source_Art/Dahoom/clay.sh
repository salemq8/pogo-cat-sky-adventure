#!/bin/bash
# clay.sh "views" [mode]: sculpt pictures with the drawing's frame -> E:/PogoCat/Tests/dahoom/h_*.png  (two Blenders side by side)
cd /e/PogoCat/Source_Art/Dahoom; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; T=E:/PogoCat/Tests/dahoom; M=${2:-head}; A=($1); H=$(( (${#A[@]}+1)/2 )); a="${A[@]:0:$H}"; b="${A[@]:$H}"
ARMDEG=${ARMDEG:-40} nice "$BL" -b --python clay.py -- - "$a" $T/h $M $3 2>&1 | grep -E "Error|error|CLAY|line" & [ -n "$b" ] && { ARMDEG=${ARMDEG:-40} nice "$BL" -b --python clay.py -- - "$b" $T/h $M $3 2>&1 | grep -E "Error|error|CLAY|line" & }; wait
