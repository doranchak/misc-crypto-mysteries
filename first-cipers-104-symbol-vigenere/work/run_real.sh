#!/bin/bash
# run psolve on the real transcription under several period/group/restart hypotheses
for cfg in "4 0012 sent" "4 0123 sent" "4 0012 none" "4 0123 none" "2 01 sent"; do
  set -- $cfg; f=../results/real_P$1_$2_$3.txt
  /opt/homebrew/bin/python3.11 prep.py real $f $1 $2 $3
  ./psolve $f 20 300000 7 15 0.3 0 > ${f%.txt}_out.txt
  echo "$cfg: best $(grep '^BEST' ${f%.txt}_out.txt | cut -d' ' -f2); top-5: $(grep '^R' ${f%.txt}_out.txt | sort -k3 -g -r | head -5 | cut -d' ' -f3 | tr '\n' ' ')"
done
