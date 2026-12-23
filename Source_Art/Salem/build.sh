#!/bin/bash
# build.sh  -> texture + rig + clips + fbx (run salem_shape.py / quad.py / salem_face.py / salem_model.py / salem_uv.py first when shapes change)
cd /e/PogoCat/Source_Art/Salem; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; [ "$1" = nopaint ] || nice -n 10 py -3.12 salem_paint.py
nice -n 10 "$BL" -b --python salem_build.py -- "E:\\PogoCat\\PogoCat_Unity_Salem\\Assets\\PogoCat\\Models\\Salem.fbx" 2>&1 | grep -E "TRIS|SAVED|Error|error|Trace|line"
