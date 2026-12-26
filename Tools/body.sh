#!/bin/bash
# body.sh <out folder name> [-only salem,omar] [-parts clips,hands,fades,cars,measure] [-clip Wave] [-bones 2]  -> pictures of all characters in Tests/<name>, no window
O=$1; shift; L=/e/PogoCat/Tools/streamer_body.log; mkdir -p /e/PogoCat/Tests/$O
nice -n 10 "/c/Program Files/Unity/Hub/Editor/6000.5.3f1/Editor/Unity.exe" -batchmode -quit -projectPath "E:\\PogoCat\\StreamerParty_Unity" -executeMethod PogoCat.EditorTools.BodyShots.Run -out "E:/PogoCat/Tests/$O" -logFile "$(cygpath -w $L)" "$@"
c=$?; echo "unity exit $c"; grep -E "error CS|Exception|^\[PC\]" "$L" | awk '!s[$0]++' | head -${LINES_MAX:-12}; grep -A6 "Exception" "$L" | head -12; exit $c
