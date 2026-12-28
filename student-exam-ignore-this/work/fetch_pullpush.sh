#!/bin/sh
# Fetch all comments of a Reddit thread from api.pullpush.io (pages of 100, ascending by time).
# usage: sh work/fetch_pullpush.sh <link_id> <outdir>
id=$1; out=$2; after=1104537600; i=0
mkdir -p "$out"
while [ $i -lt 10 ]; do
  curl -s -m 110 "https://api.pullpush.io/reddit/search/comment/?link_id=$id&size=100&sort=asc&sort_type=created_utc&after=$after" -o "$out/pp_${id}_$i.json"
  n=$(/opt/homebrew/bin/python3.11 -I -c "import json,sys; d=json.load(open(sys.argv[1]))['data']; print(len(d), max([c['created_utc'] for c in d] or [0]))" "$out/pp_${id}_$i.json" 2>/dev/null)
  echo "page $i: $n"
  cnt=${n% *}; last=${n#* }
  [ -z "$cnt" ] && break
  [ "$cnt" -lt 100 ] && break
  after=$((last - 1)); i=$((i+1))
done
