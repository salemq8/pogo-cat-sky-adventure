#!/bin/bash
# all.sh  -> weights, uv, paint, rig and fbx of all three, one after the other (easy on the memory)
for c in ${@:-Dhari Salem Omar}; do bash /e/PogoCat/Source_Art/Human/remake.sh $c > /e/PogoCat/Source_Art/Human/build/$c.log 2>&1; echo "$c: $(grep -E 'SAVED|Error|painted' /e/PogoCat/Source_Art/Human/build/$c.log | tr '\n' ' ')"; done
