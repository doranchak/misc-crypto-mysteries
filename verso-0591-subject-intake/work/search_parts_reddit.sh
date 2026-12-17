#!/bin/zsh
# list posts+comments (no text query) since puzzle time in each subreddit; grep locally for 0591
for sr in ARG ciphers Decoders Cipher CodesAndCiphers puzzles codes; do
  for kind in posts comments; do
    out=l_${kind}_$sr.json
    for i in 1 2 3; do
      curl -s "https://arctic-shift.photon-reddit.com/api/$kind/search?subreddit=$sr&after=2026-12-15T14:00:00&limit=auto" -o $out
      grep -q '"data":\[' $out && break; sleep 8
    done
    n=$(/opt/homebrew/bin/python3.11 -I -c "import json,sys;d=json.load(open('$out'));print(len(d.get('data') or []), d.get('error'))" 2>&1)
    h=$(grep -o '0591[^"]\{0,40\}' $out | sort -u | head -5 | tr '\n' ' ')
    echo "$sr $kind n=$n hits: $h"
    sleep 3
  done
done
