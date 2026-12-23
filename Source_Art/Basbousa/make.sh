#!/bin/bash
# make.sh -> assembles Basbousa.blend and the FBX files inside the Unity project
cd /e/PogoCat/Source_Art/Basbousa; nice -n 10 "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --python-exit-code 3 --python bas_build.py -- E:/PogoCat/PogoCat_Unity_Basbousa/Assets/PogoCat/Models > build/make.log 2>&1; grep -E "TRIS|CLIPS|SAVED|Error|line" build/make.log
