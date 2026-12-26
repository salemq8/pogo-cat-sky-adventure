#!/bin/bash
mkdir -p /e/PogoCat/Tests/dcar/tmp; export TMP="E:\\PogoCat\\Tests\\dcar\\tmp" TEMP="E:\\PogoCat\\Tests\\dcar\\tmp"
# usage: unity.sh Class.Method [extra args]
M=$1; shift
L="/e/PogoCat/Tools/dhcar_$(echo $M | tr '.' '_').log"
"/c/Program Files/Unity/Hub/Editor/6000.5.3f1/Editor/Unity.exe" -batchmode -nographics -quit -projectPath "E:\\PogoCat\\StreamerParty_Unity_DhariCar" -executeMethod PogoCat.EditorTools.$M -logFile "$(cygpath -w $L)" "$@"
c=$?; echo "unity exit $c"; grep -E "error CS|Exception|^\[PC\]" "$L" | sort -u | head -${LINES_MAX:-30}; exit $c
