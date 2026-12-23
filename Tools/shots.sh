#!/bin/bash
# shots.sh <exe> "<args>" ["<args>" ...]  -> one game process per argument, all at once
X=$1; shift; T='E:\PogoCat\Tests\shots'; i=0
for a in "$@"; do i=$((i+1)); timeout ${TO:-100} "$X" -screen-fullscreen 0 -screen-width 1600 -screen-height 900 -shots "$T" $a -logFile "$T\\s$i.log" >/dev/null 2>&1 & done; wait
grep -hE "Exception" -A3 /e/PogoCat/Tests/shots/s*.log | sort | uniq -c | sort -rn | head
