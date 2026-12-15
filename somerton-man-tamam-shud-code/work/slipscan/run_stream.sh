#!/bin/zsh
# Stream one big compressed file through feed.py into N parallel slipscan processes.
# Usage: run_stream.sh RUN_DIR PYTHON KIND FILE NAME OUT_DIR N
R=$1; PY=$2; KIND=$3; F=$4; NAME=$5; O=$6; N=${7:-4}
mkdir -p $O $R/fifo
outs=()
for i in $(seq 0 $((N-1))); do
  f=$R/fifo/${NAME}_$i; rm -f $f; mkfifo $f; outs+=$f
  ( $R/slipscan $R/patterns.txt < $f > $O/${NAME}_$i.tsv.part && mv $O/${NAME}_$i.tsv.part $O/${NAME}_$i.tsv ) &
done
7zz x -so -mmt=4 "$F" 2>/dev/null | REDDITNAME=${NAME#reddit_} FANOUT="$outs" $PY -I $R/feed.py $KIND - 2> $O/${NAME}_feed.log
wait
echo DONE >> $O/${NAME}_feed.log
