#!/bin/bash
# sim_compare.sh <name> <exe> [seeds] [noises]: the bot plays all five levels without pictures; results in Tests/dahoom/sim/<name>/L?.txt, own save folder (nothing is deleted)
N=$1; X=$2; S=${3:-3}; Z=${4:-0,0.05,0.1}; D=/e/PogoCat/Tests/dahoom/sim/$N; mkdir -p $D; T=$(cygpath -w $D)
for l in 1 2 3 4 5; do mkdir -p $D/save$l; nice -n 15 timeout 280 "$X" -batchmode -nographics -simtest $l -noise $Z -seeds $S -out "$T\\L$l.txt" -savedir "$T\\save$l" -logFile "$T\\L$l.log" >/dev/null 2>&1 & done; wait; echo "$N: $(cat $D/L?.txt | grep -c ^PASS) PASS, $(cat $D/L?.txt | grep -vc ^PASS) other"
