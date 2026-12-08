#!/bin/sh
# Reproduce the reading-order scan: every reading of the 25x25 grid (and its reverse)
# goes through the same homophonic SA solver as the controls.
# Needs AZdecrypt's 5-gram table (5-grams_english_jarlve_reddit_v1912.gz, 26^5 bytes once gunzipped).
set -e
cd "$(dirname "$0")"
NG=${NG:-$HOME/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz}
[ -f en5.bin ] || gunzip -c "$NG" > en5.bin
gcc -O3 -o hsolve hsolve.c -lm
python3 readings.py
mkdir -p rdout
ls rd/*.txt | xargs -P 16 -I{} sh -c 'b=$(basename {} .txt); ./hsolve en5.bin 5 0.75 {} 400000 6 11 200 2 rdout/$b.out > /dev/null'
for f in rdout/*.out; do sort -rn "$f" | head -1 | awk -v n="$(basename "$f" .out)" '{print $1, n}'; done | sort -rn | head
# controls: python3 make_controls.py 3 (writes ctl0..9.txt/.pt from an English corpus), then
#   ./hsolve en5.bin 5 0.75 ctlK.txt 400000 6 21 200 2 ctlK.out
