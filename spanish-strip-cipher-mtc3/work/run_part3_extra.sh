#!/bin/zsh
# Part 3 extra runs: (1) CH/LL digraph-letter polish of the es_merged pool, (2) crib scans, (3) no-decade-rule pipeline.
G=${SCRATCH:-/private/tmp/claude-501/s/810674990304/scratchpad/ssc}
./wsolve ../src/ct3.txt lm/es5.bin $G/dict_es.txt -iters 1000000 -r 360 -dec -maxh 5 -T0 0.01 -T1 0.0005 -pword 0 -digraph -initkeys $G/p3_es_merged_pool.txt -out $G/p3_es_digraph_polish.txt > ../results/part3/es_digraph_polish_ranks.txt 2>&1
./run_cribs.sh ../src/ct3.txt ../results/part3/cribs $G/dict_es.txt 200000 $(cat cribs_part3.txt) > ../results/part3/crib_scan.tsv
DEC=" " ./run_part3.sh es_nodec lm/es5.bin $G/dict_es.txt 360
