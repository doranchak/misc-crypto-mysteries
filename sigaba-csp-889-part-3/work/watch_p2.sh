#!/bin/bash
# periodically rank partial phase-1 output and run phase 2 on new strong candidates
S=/private/tmp/claude-501/s/008960305049/scratchpad/t04
touch $S/p2_done_cfgs.txt
while true; do
  cat $S/p1_all.txt.lanes.bin $S/p1_b.txt.lanes.bin $S/p1_c.txt.lanes.bin > $S/partial_w.bin 2>/dev/null
  /opt/homebrew/bin/python3.11 rank.py $S/partial_w.bin $S/rank_w.txt 400 > /dev/null 2>&1
  # candidates with log10p <= -3.5 or raw score >= 26 (208/8), not yet done
  awk '$4 <= -3.5 || $2 >= 208' $S/rank_w.txt | sort -k4 -g | awk 'NR==FNR {d[$1]=1; next} !($1 in d)' $S/p2_done_cfgs.txt - > $S/cand_w.txt
  if [ -s $S/cand_w.txt ]; then
    awk '{print $1}' $S/cand_w.txt >> $S/p2_done_cfgs.txt
    ./p2run lanes_32.txt $S/cand_w.txt 1000 2 8 >> $S/p2_watch_log.txt 2>&1
    if grep -q SOLUTION $S/p2_watch_log.txt; then echo FOUND >> $S/p2_watch_log.txt; break; fi
  fi
  if ! pgrep -f "p1run lanes_32.txt" > /dev/null; then echo "phase1 finished" >> $S/p2_watch_log.txt; break; fi
  sleep 600
done
