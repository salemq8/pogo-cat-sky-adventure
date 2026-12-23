#!/bin/bash
# simtest_char.sh <exe> <seeds> <noises> <character> -> five processes, one per level, results in Tests/${OUT:-sim_char}/<character>
X=$1; S=$2; N=$3; C=$4; D=/e/PogoCat/Tests/${OUT:-sim_char}/$C; mkdir -p $D; T=$(cygpath -w $D)
for l in 1 2 3 4 5; do nice -n 15 timeout 280 "$X" -batchmode -nographics -simtest $l -noise $N -seeds $S -char $C -out "$T\\L$l.txt" -logFile "$T\\L$l.log" >/dev/null 2>&1 & done; wait; cat $D/L?.txt
