#!/bin/bash
# ears_unity.sh: paint of the head, export to the Unity copy (about 60 s)
cd /e/PogoCat/Source_Art/Dahoom; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2; nice -n 10 py -3.12 dah_paint_head.py >build/feet/paint_head.log 2>&1 || { tail -5 build/feet/paint_head.log; exit 1; }
nice -n 10 py -3.12 view.py "090 270" E:/PogoCat/Tests/dahoom/vr all "" 1 raw=1 zo=5 >/dev/null 2>&1; ./export_all.sh
