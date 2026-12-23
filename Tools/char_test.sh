#!/bin/bash
# char_test.sh <exe> "<args>" ...  -> windowless character checks + pictures in Tests/$OUT, one low-priority process per argument
X=$1; shift; D=/e/PogoCat/Tests/${OUT:-chars}; mkdir -p $D; T=$(cygpath -w $D); i=0
for a in "$@"; do i=$((i+1)); nice -n 15 timeout ${TO:-110} "$X" -batchmode -chars "$T" $a -logFile "$T\\run$i.log" >/dev/null 2>&1 & done; wait
cat $D/chars_*.txt; grep -hE "Exception|not supported" -A3 $D/run*.log | sort | uniq -c | sort -rn | head
