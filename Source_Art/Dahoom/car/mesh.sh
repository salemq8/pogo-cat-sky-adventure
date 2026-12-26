#!/bin/bash
# rebuilds the shape: outlines of the tail lamp, cutting, small parts, thinning in Blender (~20 s), then the paint and the model (~25 s)
cd /e/PogoCat/Source_Art/Dahoom/car
export OMP_NUM_THREADS=4 OPENBLAS_NUM_THREADS=4 NUMBA_NUM_THREADS=4
py -3.12 lamptrace.py
py -3.12 cut_all.py ${1:-2.0} & py -3.12 car_more.py & wait
py -3.12 thin.py && "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b -t 4 --factory-startup -P dec_blender.py -- build/fine_all.npz build/dec.npz "body=9000 wind=300 back=300 side=420 grille=160 intake=60 exh=60 mirror=620 mglass=60 fin=420 lamp_dark=2600" 2>&1 | grep -E "Error|error|Trace"
py -3.12 car_build.py
