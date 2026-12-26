#!/bin/bash
# dahoom_test.sh <exe> "<ids> <char> <lang> [stage]" ... -> windowless checks of Dahoom + pictures in Tests/${OUT:-dahoom/game}, one low-priority process per argument, own save folder
X=$1; shift; D=/e/PogoCat/Tests/${OUT:-dahoom/game}; mkdir -p $D; T=$(cygpath -w $D); i=0
for a in "$@"; do set -- $a; i=$((i+1)); mkdir -p "$D/save$i"; nice -n 15 timeout ${TO:-115} "$X" -batchmode -dahoom "$T" -ids $1 -char $2 -lang $3 -stage ${4:-0} -savedir "$T\\save$i" -logFile "$T\\run$i.log" >/dev/null 2>&1 & done; wait
cat $D/dahoom_*.txt; grep -hE "Exception|\[(Omar|Dhari|Dahoom)\]" -A3 $D/run*.log | sort | uniq -c | sort -rn | head
