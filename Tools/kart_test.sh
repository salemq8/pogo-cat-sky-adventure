#!/bin/bash
# kart_test.sh <exe> "<part> <track> <driver> <lang>" ... -> windowless kart checks + pictures in Tests/${OUT:-karts}, one low-priority process per argument
X=$1; shift; D=/e/PogoCat/Tests/${OUT:-karts}; mkdir -p $D; T=$(cygpath -m $D); i=0
for a in "$@"; do set -- $a; i=$((i+1)); nice -n 15 timeout ${TO:-115} "$X" -batchmode -kart "$T" -part $1 -track $2 -driver $3 -lang $4 -laps ${LAPS:-1} ${EXTRA} -level ${LEVEL:-1} -logFile "$T/run_$1_$2_$3_$4.log" >/dev/null 2>&1 & done; wait
cat $D/kart_*.txt; grep -hE "Exception" -A3 $D/run_*.log | sort | uniq -c | sort -rn | head -${LINES_MAX:-14}
