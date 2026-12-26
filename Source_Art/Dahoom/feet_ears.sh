#!/bin/bash
# feet_ears.sh: after a change of the shoes or the ears in dah_shape.py: sculpt the shoe, topology, model, unwrap, shading of both atlases, paint of both (about 60 s); stops at the first step that fails
cd /e/PogoCat/Source_Art/Dahoom; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2; P="nice -n 10 py -3.12"; L=build/feet; mkdir -p $L
fail(){ echo "FAILED at $1"; tail -12 $L/$1.log; exit 1; }
t(){ echo "$SECONDS s  $1"; }
if [ "$1" != paint ]; then
if [ "$1" != ears ]; then $P dah_shape.py shoe >$L/shape.log 2>&1 || fail shape; t sculpt; ./quad.sh shoe >$L/quad.log 2>&1 || fail quad; cat $L/quad.log; fi
$P dah_model.py >$L/model.log 2>&1 || fail model; t model
nice -n 10 "$BL" -b --python-exit-code 3 --python dah_uv.py >$L/uv.log 2>&1 || fail uv; t unwrap
for g in Body Head; do (nice -n 10 "$BL" -b --python-exit-code 3 --python dah_ao.py -- $g >$L/ao_$g.log 2>&1; echo $? >$L/ao_$g.rc)& done; wait; for g in Body Head; do [ "$(cat $L/ao_$g.rc)" = 0 ] || fail ao_$g; done; t shading
fi
for g in body head; do ($P dah_paint_$g.py >$L/paint_$g.log 2>&1; echo $? >$L/paint_$g.rc)& done; wait; for g in body head; do [ "$(cat $L/paint_$g.rc)" = 0 ] || fail paint_$g; done; t paint
grep -hE "^UV|^saved" $L/*.log; echo FEET DONE
