#!/bin/bash
# make.sh -> assembles Basbousa.blend and the FBX files inside the Unity project of the new Basbousa version
cd /e/PogoCat/Source_Art/Basbousa_New; nice -n 10 "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --python-exit-code 3 --python bas_build.py -- E:/PogoCat/StreamerParty_Unity_Basbousa/Assets/PogoCat/Models > build/make.log 2>&1; R=$?; grep -E "TRIS|CLIPS|SAVED|Error|line" build/make.log; exit $R
