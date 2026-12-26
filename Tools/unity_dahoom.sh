#!/bin/bash
mkdir -p /e/PogoCat/Tests/dahoom/tmp; export TMP="E:\\PogoCat\\Tests\\dahoom\\tmp" TEMP="E:\\PogoCat\\Tests\\dahoom\\tmp"
# usage: unity.sh Class.Method [extra args]
M=$1; shift
L="/e/PogoCat/Tools/dahoom_$(echo $M | tr '.' '_').log"
"/c/Program Files/Unity/Hub/Editor/6000.5.3f1/Editor/Unity.exe" -batchmode -nographics -quit -projectPath "E:\\PogoCat\\StreamerParty_Unity_Dahoom" -executeMethod PogoCat.EditorTools.$M -logFile "$(cygpath -w $L)" "$@"
c=$?; echo "unity exit $c"; grep -E "error CS|Exception|^\[PC\]" "$L" | sort -u | head -${LINES_MAX:-30}; exit $c
