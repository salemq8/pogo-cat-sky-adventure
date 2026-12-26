#!/bin/bash
# remake.sh Salem|Omar|Dhari [part...]  -> sculpt the named parts, topology, face, weights, uv, paint, rig, clips, fbx.   NOUV=1 keeps uv and paint (only weights or clips changed)
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=2 TEMP="E:\\PogoCat\\Tests\\tmp" TMP="E:\\PogoCat\\Tests\\tmp"; mkdir -p /e/PogoCat/Tests/tmp; C=$1; shift; l=${C,,}; cd /e/PogoCat/Source_Art/$C; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; declare -A N=([Salem]=3200 [Omar]=2900 [Dhari]=3400 [head]=5200 [hoodie]=5600 [tee]=3800 [trousers]=1900)
if [ $# -gt 0 ]; then nice -n 10 py -3.12 ${l}_shape.py "$@" || exit 1; for p in "$@"; do f=${N[$p]}; [ $p = hand ] && f=${N[$C]}; nice -n 10 "$BL" -b --python quad.py -- $p $f > build/quad_$p.log 2>&1 & done; wait; for p in "$@"; do grep -h -E "QUAD|FAILED|Error" build/quad_$p.log; done; nice -n 10 py -3.12 ${l}_face.py | cut -c1-120; fi
py -3.12 ${l}_model.py | cut -c1-200 || exit 1
[ "$NOUV" ] || { nice -n 10 "$BL" -b --python ${l}_uv.py 2>&1 | grep -E "Error|line"; [ "$NOPAINT" ] || nice -n 10 py -3.12 ${l}_paint.py; }
[ -f textures/${C}_Color.png ] && cp -u textures/${C}_Color.png textures/${C}_Eyes.png /e/PogoCat/StreamerParty_Unity/Assets/PogoCat/Textures/
nice -n 10 "$BL" -b --python ${l}_build.py -- "E:\\PogoCat\\StreamerParty_Unity\\Assets\\PogoCat\\Models\\$C.fbx" 2>&1 | grep -E "TRIS|SAVED|CLIP|Error|error|Trace|line"
