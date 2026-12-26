#!/bin/bash
# clay.sh -> sheet of clay views (three Blender processes)
cd /e/PogoCat/Source_Art/Basbousa_New; T=E:/PogoCat/Tests/bas2; for g in "f l" "b q hq" "hf hl hb"; do nice -n 12 "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --python look_raw.py -- "$g" $T/clay > build/clay_${g// /_}.log 2>&1 & done; wait
cd /e/PogoCat/Tests/bas2; py -3.12 /e/PogoCat/Tools/sheet.py $T/clay1.png 3 480 clay_hf.png clay_hq.png clay_hl.png; py -3.12 /e/PogoCat/Source_Art/Basbousa_New/overlay.py $T/ov.png
