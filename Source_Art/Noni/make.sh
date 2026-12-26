#!/bin/bash
# make.sh -> assembles Noni.blend and the FBX files inside the Unity project of the Noni version
cd /e/PogoCat/Source_Art/Noni; nice -n 10 "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b --python-exit-code 3 --python noni_build.py -- E:/PogoCat/StreamerParty_Unity_Noni/Assets/PogoCat/Models > build/make.log 2>&1; R=$?; grep -E "TRIS|CLIPS|SAVED|Error|line" build/make.log; exit $R
