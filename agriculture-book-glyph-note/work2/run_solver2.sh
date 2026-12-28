#!/bin/sh
# Homophonic solver screen for the real-photo transcription. Usage: run_solver2.sh SCRATCH AZDECRYPT_NGRAM_DIR
# Needs the azsolve binary and lm/*.bin from work/run_solver.sh plus cs5/sk5/pl5 built by work2/build_table.py
# (OpenSubtitles 2018 samples, diacritics stripped, quantile-matched to the English table -> English settings).
S=$1; NG=$2; cd "$S/solve2" || exit 1
run() { # lm factor ew temp file restarts
  "$S/azsolve" $5.txt ../lm/$1.bin -n 5 -factor $2 -ew $3 -temp $4 -r $6 -t 18 -q 2>/dev/null | grep "^RANK 0" | awk '{print $6}'; }
for l in cs5 sk5 pl5 en5; do
  for f in real real_rev shuf0 shuf1 shuf2 shuf3 shuf4 shuf5; do echo "$l $f $(run $l 55.92 0.75 550 $f 72)"; done
done
for c in cs sk pl; do for k in 0 1 2; do for v in "" _rev; do
  echo "${c}5 ctrl_$c$k$v $(run ${c}5 55.92 0.75 550 ctrl_$c$k$v 18)"; done; done; done
for l in german french spanish italian dutch portuguese swedish danish finnish; do
  fac=$(grep factor "$NG/Languages/5-grams_${l}_jarlve_wortschatz_v1.ini" | cut -d= -f2 | tr -d '\r')
  for f in real real_rev shuf0 shuf1 shuf2; do echo "$l $f $(run $l $fac 1 800 $f 36)"; done
done
