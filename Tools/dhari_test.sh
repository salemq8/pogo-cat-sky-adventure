#!/bin/bash
# dhari_test.sh <exe> "<ids> <char> <lang>" ... -> windowless checks of Dhari and the friends + pictures in Tests/${OUT:-dhari}, one low-priority process per argument
X=$1; shift; D=/e/PogoCat/Tests/${OUT:-dhari}; mkdir -p $D; T=$(cygpath -w $D); i=0
for a in "$@"; do set -- $a; i=$((i+1)); nice -n 15 timeout ${TO:-115} "$X" -batchmode -dhari "$T" -ids $1 -char $2 -lang $3 -logFile "$T\\run$i.log" >/dev/null 2>&1 & done; wait
cat $D/dhari_*.txt; grep -hE "Exception|\[(Omar|Dhari)\]" -A3 $D/run*.log | sort | uniq -c | sort -rn | head
