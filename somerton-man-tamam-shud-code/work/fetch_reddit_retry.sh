#!/bin/zsh
# Retry Arctic Shift fetches whose JSON has "error" (run from work/)
cd ../src/reddit
for f in post_*.json comments_*.json; do
  if grep -q '"error":"' $f || [ ! -s $f ]; then
    id=${${f#*_}%.json}
    if [[ $f == post_* ]]; then u="https://arctic-shift.photon-reddit.com/api/posts/ids?ids=$id"; else u="https://arctic-shift.photon-reddit.com/api/comments/search?link_id=$id&limit=100"; fi
    for t in 1 2 3 4; do
      curl -s -m 90 "$u" -o $f
      grep -q '"error":"' $f || break
      sleep $((t*5))
    done
    sleep 3
  fi
done
