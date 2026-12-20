#!/bin/bash
# page through all posts/comments of an author (Arctic Shift), ascending
# usage: fetch_author.sh <outdir> <author> <posts|comments>
cd "$1"; a="$2"; kind="$3"
after=2005-01-01; i=1
while true; do
  for try in 1 2 3 4 5; do
    curl -s "https://arctic-shift.photon-reddit.com/api/$kind/search?author=$a&limit=100&sort=asc&after=$after" -o ${a}_${kind}_$i.json
    if grep -q '"data":\[' ${a}_${kind}_$i.json; then break; fi
    sleep 5
  done
  n=$(/opt/homebrew/bin/python3.11 -I -c "import json;d=json.load(open('${a}_${kind}_$i.json'))['data'];print(len(d))")
  echo "$kind page $i: $n"
  if [ "$n" = "0" ]; then rm ${a}_${kind}_$i.json; break; fi
  after=$(/opt/homebrew/bin/python3.11 -I -c "import json;d=json.load(open('${a}_${kind}_$i.json'))['data'];print(max(c['created_utc'] for c in d))")
  i=$((i+1))
  if [ "$n" -lt 100 ]; then break; fi
done
