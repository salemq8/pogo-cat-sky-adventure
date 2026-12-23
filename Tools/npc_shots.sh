#!/bin/bash
# npc_shots.sh <exe> "<ids> <lang>" ...  -> windowless Salem checks + pictures in Tests/npc, one low-priority process per argument
X=$1; shift; D=/e/PogoCat/Tests/${OUT:-npc}; mkdir -p $D; T=$(cygpath -w $D); i=0
for a in "$@"; do set -- $a; i=$((i+1)); nice -n 15 timeout ${TO:-100} "$X" -batchmode -npc "$T" -ids $1 -lang $2 -logFile "$T\\run$i.log" >/dev/null 2>&1 & done; wait
grep -hE "Exception|\[Salem\]|not supported" -A3 $D/run*.log | sort | uniq -c | sort -rn | head
