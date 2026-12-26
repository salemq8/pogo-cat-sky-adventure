#!/bin/bash
# dahoom_shots.sh "<parts>" -> pictures of the Dahoom prefab with the shader of the game in Tests/dahoom/engine, no window
mkdir -p /e/PogoCat/Tests/dahoom/tmp; export TMP="E:\\PogoCat\\Tests\\dahoom\\tmp" TEMP="E:\\PogoCat\\Tests\\dahoom\\tmp"; L=/e/PogoCat/Tools/dahoom_shots.log
nice -n 10 "/c/Program Files/Unity/Hub/Editor/6000.5.3f1/Editor/Unity.exe" -batchmode -quit -projectPath "E:\\PogoCat\\StreamerParty_Unity_Dahoom" -executeMethod PogoCat.EditorTools.DahoomShots.Run -out "E:/PogoCat/Tests/dahoom/engine" -parts "$1" -logFile "$(cygpath -w $L)"
c=$?; echo "unity exit $c"; grep -E "error CS|Exception|^\[PC\]" "$L" | awk '!s[$0]++' | head -12; grep -A6 "Exception" "$L" | head -12; exit $c
