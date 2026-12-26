#!/bin/bash
# ears_look.sh: ears again, then large pictures of the painted model from eight sides (Tests/dahoom/vr_*.png)
cd /e/PogoCat/Source_Art/Dahoom; bash feet_ears.sh ${1:-ears} || exit 1; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2; T=E:/PogoCat/Tests/dahoom
for g in "000 045 090" "135 180" "225 270 315"; do (nice -n 10 py -3.12 view.py "$g" $T/vr all "" 1 raw=1 zo=5 >/dev/null 2>&1)& done; wait; echo LOOK DONE
