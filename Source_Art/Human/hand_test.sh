#!/bin/bash
# hand_test.sh [faces] -> picture of all hand shapes in the scratch folder
cd /e/PogoCat/Source_Art/Human; BL="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"; nice py -3.12 hand_test.py sculpt && nice "$BL" -b --python quad.py -- hand ${1:-2600} 2>&1 | grep -E "QUAD|Error|FAIL"; nice "$BL" -b --python hand_test.py -- "$(cygpath -m "${OUT:-/e/PogoCat/Tests/hands.png}")" 2>&1 | grep -E "Error|error|line|faces"
