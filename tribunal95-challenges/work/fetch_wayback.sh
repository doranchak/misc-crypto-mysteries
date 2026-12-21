#!/bin/bash
# Fetch Wayback CDX lists and the thread snapshots for the 12 Tribunal95 challenge threads.
D=/Users/doranchak/projects/github/misc-crypto-mysteries/tribunal95-challenges/src/wayback
for p in "q9z3ij/challenge_1" "qey5qw/challenge_2" "rtigu6/challenge_3" "sausat/challenge_4" "sfnyyn/challenge_5" "sl5a14/challenge_6" "ubkhos/challenge_7" "vgiata/challenge_8" "w6qu7j/challenge_9" "xbfwsh/challenge_10" "ymogf6/challenge_11" "z5dahx/challenge_12"; do
  id=${p%%/*}
  f=$D/cdx_$id.txt
  for t in 1 2 3 4 5; do
    if [ -s $f ] && ! grep -q "Temporarily" $f; then break; fi
    curl -s -m 60 "https://web.archive.org/cdx/search/cdx?url=reddit.com/r/codes/comments/$p*&output=txt" -o $f
    if grep -q "Temporarily" $f; then sleep 20; fi
  done
  echo "$id cdx lines: $(wc -l < $f)"
done
echo CDXDONE
