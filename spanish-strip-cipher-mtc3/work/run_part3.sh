#!/bin/zsh
# usage: run_part3.sh TAG NGRAM_BIN DICT RESTARTS [extra wsolve args]
# n-gram (AZ-style) constrained pool -> word-segmentation polish of every pool key; logs in ../results/part3/
TAG=$1; NG=$2; DICT=$3; R=$4; shift 4
DEC=${DEC--dec}
G=${SCRATCH:-/private/tmp/claude-501/s/810674990304/scratchpad/ssc}
mkdir -p ../results/part3
./sscsolve ../src/ct3.txt $NG -n 5 -A 26 -factor 58.61 -ew 1 -temp 800 -iters 5000000 -r $R -t 18 -q ${=DEC} -maxh 5 -out $G/p3_${TAG}_pool.txt > ../results/part3/${TAG}_pool_ranks.txt 2>&1
./wsolve ../src/ct3.txt $NG $DICT -iters 1000000 -r $R ${=DEC} -maxh 5 -T0 0.01 -T1 0.0005 -pword 0 -initkeys $G/p3_${TAG}_pool.txt -out $G/p3_${TAG}_polish.txt "$@" > ../results/part3/${TAG}_polish_ranks.txt 2>&1
head -4 ../results/part3/${TAG}_polish_ranks.txt
