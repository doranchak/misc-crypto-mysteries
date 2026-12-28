#!/bin/sh
# Czech letters+space screen (azsolve27, 27^5 table from build_table27.py). Usage: run_spaced.sh SCRATCH
# Output lines: name score [accuracy for controls] ; then word coverage lines: name score letter_share long_words
S=$1; cd "$S/solve2" || exit 1
for f in ctrl_cs27_0 ctrl_cs27_1 ctrl_cs27_2; do
  echo "$f $("$S/azsolve27" $f.txt ../lm/cs5s.bin -A 27 -n 5 -factor 55.91 -ew 1 -temp 800 -r 18 -t 18 -q -truth ${f}_truth.txt 2>/dev/null | grep '^RANK 0' | awk '{print $6, $8}')"
  python3 -c "import sys; s=open('$f.txt').read().split(); open('${f}_rev.txt','w').write(' '.join(s[::-1])+'\n')"
  echo "${f}_rev $("$S/azsolve27" ${f}_rev.txt ../lm/cs5s.bin -A 27 -n 5 -factor 55.91 -ew 1 -temp 800 -r 18 -t 18 -q 2>/dev/null | grep '^RANK 0' | awk '{print $6}')"
done
for f in real real_rev shuf0 shuf1 shuf2 shuf3 shuf4 shuf5; do
  "$S/azsolve27" $f.txt ../lm/cs5s.bin -A 27 -n 5 -factor 55.91 -ew 1 -temp 800 -r 72 -t 18 -q -out best27_$f.txt 2>/dev/null | grep '^RANK 0' | awk -v f=$f '{print f, $6}'
done
echo WORDCOV
/opt/homebrew/bin/python3.11 "$(dirname "$0")/wordcov.py" ../corp/words_cs.txt best27_real.txt best27_real_rev.txt best27_shuf*.txt
