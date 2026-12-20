#!/bin/bash
# page through all r/MBS47 comments (Arctic Shift), ascending
cd "$1"
after=2018-01-01
i=1
while true; do
  for try in 1 2 3 4 5; do
    curl -s "https://arctic-shift.photon-reddit.com/api/comments/search?subreddit=MBS47&limit=100&sort=asc&after=$after" -o comments_asc_$i.json
    if grep -q '"data":\[' comments_asc_$i.json; then break; fi
    sleep 5
  done
  n=$(/opt/homebrew/bin/python3.11 -I -c "import json,sys;d=json.load(open('comments_asc_$i.json'))['data'];print(len(d))")
  echo "page $i: $n"
  if [ "$n" = "0" ]; then rm comments_asc_$i.json; break; fi
  after=$(/opt/homebrew/bin/python3.11 -I -c "import json;d=json.load(open('comments_asc_$i.json'))['data'];print(max(c['created_utc'] for c in d))")
  i=$((i+1))
  if [ "$n" -lt 100 ]; then break; fi
done
