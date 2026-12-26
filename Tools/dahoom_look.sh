#!/bin/bash
# dahoom_look.sh <exe> <sets> <out> "<ids>" ... -> Salem, Omar, Dhari and one Dahoom per setting in the light of each level (Tests/dahoom/<out>)
X=$1; S=$2; D=/e/PogoCat/Tests/dahoom/$3; shift 3; mkdir -p $D; T=$(cygpath -w $D); i=0
for a in "$@"; do i=$((i+1)); mkdir -p "$D/save$i"; nice -n 15 timeout 110 "$X" -batchmode -dahoom "$T" -look "$S" -ids $a -char cat -lang ar -savedir "$T\\save$i" -logFile "$T\\run$i.log" >/dev/null 2>&1 & done; wait
grep -hE "Exception|NullRef" -A3 $D/run*.log | sort | uniq -c | sort -rn | head -8; ls $D/*.png | wc -l; cat $D/dahoom_*.txt
