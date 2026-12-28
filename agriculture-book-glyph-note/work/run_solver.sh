#!/bin/sh
# Re-run the homophonic solver screen. Usage: run_solver.sh SCRATCH_DIR AZDECRYPT_NGRAM_DIR
# Needs: gcc; AZdecrypt n-gram tables (Jarl Van Eycke) unpacked from .gz.
set -e
W=$(cd "$(dirname "$0")" && pwd); S=$1; NG=$2
mkdir -p "$S/lm" "$S/solve"
gcc -O3 -march=native -o "$S/azsolve" "$W/azsolve.c" -lpthread -lm
gunzip -c "$NG/5-grams_english_jarlve_reddit_v1912.gz" > "$S/lm/en5.bin"
/opt/homebrew/bin/python3.11 "$W/make_inputs.py" "$S/solve"
cd "$S/solve"
for f in ctrl1 real real_rev coarse shuf0 shuf1 shuf2 shuf3 shuf4 shuf5; do
  "$S/azsolve" $f.txt ../lm/en5.bin -n 5 -factor 55.92 -ew 0.75 -temp 550 -r 18 -t 18 -q 2>/dev/null | grep "^RANK 0" | awk -v f=$f '{print "en", f, $6}'
done
for l in german french spanish italian dutch portuguese swedish danish finnish; do
  ini="$NG/Languages/5-grams_${l}_jarlve_wortschatz_v1.ini"; fac=$(grep factor "$ini" | cut -d= -f2 | tr -d '\r')
  gunzip -c "$NG/Languages/5-grams_${l}_jarlve_wortschatz_v1.gz" > "$S/lm/$l.bin"
  for f in real real_rev shuf0 shuf1 shuf2; do
    "$S/azsolve" $f.txt ../lm/$l.bin -n 5 -factor $fac -ew 1 -temp 800 -r 18 -t 18 -q 2>/dev/null | grep "^RANK 0" | awk -v l=$l -v f=$f '{print l, f, $6}'
  done
done
