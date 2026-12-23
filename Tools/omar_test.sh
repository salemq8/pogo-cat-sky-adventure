#!/bin/bash
# omar_test.sh <exe> "<ids> <char> <lang>" ... -> windowless checks of Omar + pictures in Tests/${OUT:-omar}, one low-priority process per argument
X=$1; shift; D=/e/PogoCat/Tests/${OUT:-omar}; mkdir -p $D; T=$(cygpath -w $D); i=0
for a in "$@"; do set -- $a; i=$((i+1)); nice -n 15 timeout ${TO:-115} "$X" -batchmode -omar "$T" -ids $1 -char $2 -lang $3 -logFile "$T\\run$i.log" >/dev/null 2>&1 & done; wait
cat $D/omar_*.txt; grep -hE "Exception|\[Omar\]" -A3 $D/run*.log | sort | uniq -c | sort -rn | head
