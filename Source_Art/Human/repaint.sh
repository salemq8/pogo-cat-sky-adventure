#!/bin/bash
# repaint.sh Omar ...  -> only the colours, then rig + fbx again
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2; for c in "$@"; do cd /e/PogoCat/Source_Art/$c; nice -n 10 py -3.12 ${c,,}_paint.py 2>&1 | tail -3; NOUV=1 bash ../Human/remake.sh $c 2>&1 | grep -E "SAVED|Error"; done
