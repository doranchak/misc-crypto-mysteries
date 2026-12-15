#!/bin/bash
# Homophonic solver runs (azsolve.c, AZdecrypt-style, jarlve 5-grams) on the number streams and controls.
AZ=/private/tmp/claude-501/s/966155471501/scratchpad/azsolve
LM=/private/tmp/claude-501/s/966155471501/scratchpad/lm/5g.bin
D="$(dirname "$0")/../results/homophonic"
for f in "$D"/*.txt; do
  b=$(basename "$f" .txt)
  tr=""; [ -f "$D/$b.truth" ] && tr="-truth $D/$b.truth"
  $AZ "$f" $LM -n 5 -A 26 -factor 55.92 -ew 0.75 -temp 550 -iters 3000000 -r 16 -t 16 $tr -out "$D/$b.out" -q > "$D/$b.log" 2>&1
  echo "$b $(grep -m1 RANK "$D/$b.log")"
done
