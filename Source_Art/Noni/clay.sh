#!/bin/bash
# clay.sh -> sheet of clay views (three Blender processes)
cd /e/PogoCat/Source_Art/Noni; T=E:/PogoCat/Tests/noni; for g in "f s bq" "b q hb" "hf hs hq2 hq"; do nice -n 12 "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --python look_raw.py -- "$g" $T/clay > build/clay_${g// /_}.log 2>&1 & done; wait
cd /e/PogoCat/Tests/noni; py -3.12 /e/PogoCat/Tools/sheet.py $T/clay1.png 5 400 clay_f.png clay_s.png clay_b.png clay_q.png clay_bq.png clay_hf.png clay_hs.png clay_hq2.png clay_hq.png clay_hb.png; py -3.12 /e/PogoCat/Source_Art/Noni/overlay.py $T/ov.png
