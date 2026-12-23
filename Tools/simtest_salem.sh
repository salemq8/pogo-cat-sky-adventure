#!/bin/bash
# simtest.sh <exe> <seeds> <noises> [extra args]  -> five processes, one per level
X=$1; S=$2; N=$3; shift 3; T='E:\PogoCat\Tests\sim_salem'
for l in ${LV:-1 2 3 4 5}; do nice -n 15 timeout 280 "$X" -batchmode -nographics -simtest $l -noise $N -seeds $S -out "$T\\L$l.txt" -logFile "$T\\L$l.log" "$@" >/dev/null 2>&1 & done; wait
cat /e/PogoCat/Tests/sim_salem/L?.txt
