#!/bin/bash
# face.sh -> face patches, weights, paint and build again (shape and UV unchanged)
cd /e/PogoCat/Source_Art/Noni; py -3.12 noni_face.py && py -3.12 noni_model.py && ([ "$1" = paint ] && nice -n 10 py -3.12 noni_paint.py || true) && ./make.sh
