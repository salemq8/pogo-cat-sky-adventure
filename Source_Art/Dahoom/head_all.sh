#!/bin/bash
# head_all.sh: everything after the sculpt of the head: hair, topology, face, model, unwrap, shading, paint (about 80 s); stops at the first step that fails
cd /e/PogoCat/Source_Art/Dahoom; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2; P="nice -n 10 py -3.12"; L=build/head_all; mkdir -p $L
fail(){ echo "HEAD FAILED at $1"; tail -12 $L/$1.log; exit 1; }
($P dah_hair.py >$L/hair.log 2>&1; echo $? >$L/hair.rc)& (./quad.sh head >$L/quad.log 2>&1; echo $? >$L/quad.rc)& wait
[ "$(cat $L/hair.rc)" = 0 ] || fail hair; [ "$(cat $L/quad.rc)" = 0 ] || fail quad
$P dah_face.py >$L/face.log 2>&1 || fail face; $P dah_model.py >$L/model.log 2>&1 || fail model
nice -n 10 "$BL" -b --python-exit-code 3 --python dah_uv.py >$L/uv.log 2>&1 || fail uv
nice -n 10 "$BL" -b --python-exit-code 3 --python dah_ao.py -- Head >$L/ao.log 2>&1 || fail ao
$P dah_paint_head.py >$L/paint.log 2>&1 || fail paint
grep -hE "^locks|^QUAD|^UV|^saved" $L/*.log; echo HEAD DONE
