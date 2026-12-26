#!/bin/bash
mkdir -p /e/PogoCat/Tests/bas2/tmp; export TMP="E:\\PogoCat\\Tests\\bas2\\tmp" TEMP="E:\\PogoCat\\Tests\\bas2\\tmp"
# usage: unity.sh Class.Method [extra args]
M=$1; shift
L="/e/PogoCat/Tools/basnew_$(echo $M | tr '.' '_').log"
"/c/Program Files/Unity/Hub/Editor/6000.5.3f1/Editor/Unity.exe" -batchmode -nographics -quit -projectPath "E:\\PogoCat\\StreamerParty_Unity_Basbousa" -executeMethod PogoCat.EditorTools.$M -logFile "$(cygpath -w $L)" "$@"
c=$?; echo "unity exit $c"; grep -E "error CS|Exception|^\[PC\]" "$L" | sort -u | head -${LINES_MAX:-30}; exit $c
