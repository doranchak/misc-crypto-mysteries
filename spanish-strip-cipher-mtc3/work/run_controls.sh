#!/bin/zsh
# usage: run_controls.sh SOLVER "EXTRA ARGS" ITERS RESTARTS TAG
S=$1; X=$2; IT=$3; R=$4; TAG=$5
mkdir -p ../results/controls
for k in $(seq 0 15); do
  out=$(./$S controls/c$k.txt lm/es5.bin -n 5 -A 26 -factor 58.61 -ew 1 -temp 800 -iters $IT -r $R -t 18 -q ${=X} -truth controls/c$k.truth 2>/dev/null)
  tr=$(echo "$out" | grep TRUTH | awk '{print $3}')
  best=$(echo "$out" | grep "RANK 0 " | awk '{print $6, $8}')
  nacc=$(echo "$out" | grep RANK | awk '$8>=0.9' | wc -l | tr -d ' ')
  echo "c$k truth=$tr best(score,acc)=$best restarts>=90%: $nacc/$R"
done | tee ../results/controls/$TAG.log
