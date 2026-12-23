#!/bin/bash
# build.sh  -> texture + rig + clips + fbx (run omar_shape.py / quad.py / omar_face.py / omar_model.py / omar_uv.py first when shapes change)
cd /e/PogoCat/Source_Art/Omar; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; [ "$1" = nopaint ] || nice -n 10 py -3.12 omar_paint.py
nice -n 10 "$BL" -b --python omar_build.py -- "E:\\PogoCat\\PogoCat_Unity_Omar\\Assets\\PogoCat\\Models\\Omar.fbx" 2>&1 | grep -E "TRIS|SAVED|Error|error|Trace|line"
