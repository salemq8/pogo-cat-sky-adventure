#!/bin/bash
# build.sh  -> texture + rig + clips + fbx (run dhari_shape.py / quad.py / dhari_face.py / dhari_model.py / dhari_uv.py first when shapes change)
cd /e/PogoCat/Source_Art/Dhari; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; [ "$1" = nopaint ] || nice -n 10 py -3.12 dhari_paint.py
nice -n 10 "$BL" -b --python dhari_build.py -- "E:\\PogoCat\\PogoCat_Unity_Dhari\\Assets\\PogoCat\\Models\\Dhari.fbx" 2>&1 | grep -E "TRIS|SAVED|Error|error|Trace|line"
