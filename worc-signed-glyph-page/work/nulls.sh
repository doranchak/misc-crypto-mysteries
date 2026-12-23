#!/bin/bash
# Null tests: solver best score on the real sequence vs reversed and 10 shuffles of the same glyphs.
# usage: work/nulls.sh AZSOLVE NGRAM_TABLE(spaces, 27^5)
AZ=$1; NG=$2; mkdir -p results/nulls
run() { $AZ $1 $NG -n 5 -A 27 -factor 55.91 -ew 1 -temp 800 -iters 3000000 -r 8 -t 8 -q 2>/dev/null | grep "RANK 0" | awk '{print $6}'; }
echo "real $(run results/cipher_v1.num)"
python3 -c "s=open('results/cipher_v1.num').read().split(); open('results/nulls/rev.num','w').write(' '.join(s[::-1]))"
echo "reversed $(run results/nulls/rev.num)"
for i in $(seq 1 10); do
  python3 -c "import random; random.seed($i); s=open('results/cipher_v1.num').read().split(); random.shuffle(s); open('results/nulls/shuf$i.num','w').write(' '.join(s))"
  echo "shuffle$i $(run results/nulls/shuf$i.num)"
done
