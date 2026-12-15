#!/bin/zsh
# usage: run_cribs.sh CIPHER OUTDIR DICT ITERS WORD...   (optional env TRUTH=file)
# For each crib word: wsolve -crib scan (word fixed at each consistent position, 18 restarts annealed);
# summary line per word: word, consistent positions, best position, best F, 2nd-best F.
C=$1; OUT=$2; DICT=$3; IT=$4; shift 4
mkdir -p $OUT
for w in "$@"; do
  T=""; [ -n "$TRUTH" ] && T="-truth $TRUTH"
  ./wsolve $C lm/es5.bin $DICT -iters $IT -r 18 -dec -maxh 5 -T0 0.02 -T1 0.0005 -pword 0 ${=T} -crib $w -out $OUT/crib_$w.keys > $OUT/crib_$w.log 2>/dev/null
  nc=$(grep -c "score" $OUT/crib_$w.log)
  top=$(grep "score" $OUT/crib_$w.log | sort -k4 -g -r | head -2 | awk '{printf "%s %s ", $2, $4}')
  echo "$w\t$nc\t$top" | awk -F'\t' '{split($3,a," "); printf "%s\t%s\t%s\t%s\t%s\n", $1, $2, a[1], a[2], a[4]}'
done
