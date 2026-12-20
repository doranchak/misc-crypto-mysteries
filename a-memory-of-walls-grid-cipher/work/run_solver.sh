#!/bin/zsh
# usage: run_solver.sh AZSOLVE_BIN NGRAM5_BIN CIPHER_DIR RESULTS_DIR
AZ=$1; NG=$2; CD=$3; RD=$4
for f in lr boustro rl rev blocks null_0 null_1 null_2 null_3 null_4 null_5 null_6 null_7 null_8 null_9; do
  pre=c_; [[ $f == null_* ]] && pre=
  $AZ $CD/$pre$f.txt $NG -n 5 -A 26 -factor 55.91997216058192 -ew 0.75 -temp 550 -r 16 -t 8 -iters 3000000 -out $RD/az_$f.txt -q 2>/dev/null | head -1 | sed "s/^/$f /"
done
