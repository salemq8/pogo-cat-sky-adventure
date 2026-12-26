#!/bin/bash
# look.sh Salem name "Idle:0,Wave:15" [views] [cell size] [clay]  -> Tests/look/name.png
mkdir -p /e/PogoCat/Tests/look; cd /e/PogoCat/Source_Art; c=$1; n=$2; shift 2; nice -n 10 "/c/Program Files/Blender Foundation/Blender 5.1/blender.exe" -b ${BLEND:-$c/$c.blend} --python Human/look.py -- "E:/PogoCat/Tests/look/$n.png" "$@" 2>&1 | grep -E "SHEET|Error|error|line "
