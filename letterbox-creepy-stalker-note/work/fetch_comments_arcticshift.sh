#!/bin/zsh
id=$1; out=$2; after=$3; i=$4; mkdir -p $out
while true; do
  ok=0
  for try in $(seq 1 20); do
    curl -s "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=$id&limit=100&sort=asc&after=$after" -o $out/p$i.json
    if grep -q '"data":\[' $out/p$i.json; then ok=1; break; fi
    sleep $((try*3))
  done
  if [ $ok = 0 ]; then echo "gave up at $i after=$after"; break; fi
  n=$(/opt/homebrew/bin/python3.11 -I -c "import json,sys;d=json.load(open('$out/p$i.json'));print(len(d['data'] or []))")
  last=$(/opt/homebrew/bin/python3.11 -I -c "import json,sys;d=json.load(open('$out/p$i.json'));x=d['data'];print(x[-1]['created_utc'] if x else 0)")
  echo "page $i n=$n last=$last"
  if [ "$n" -lt 100 ]; then break; fi
  if [ "$last" = "$after" ]; then echo stuck; break; fi
  after=$last; i=$((i+1))
  sleep 2
done
