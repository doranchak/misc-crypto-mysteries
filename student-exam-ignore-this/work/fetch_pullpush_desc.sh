#!/bin/sh
# Page backwards through a thread's comments on api.pullpush.io (newest first), with retries.
# usage: sh work/fetch_pullpush_desc.sh <link_id> <outdir> <first_page_json> [first_index]
id=$1; out=$2; prev=$3; i=${4:-1}; stop=$((i+7))
while [ $i -lt $stop ]; do
  before=$(/opt/homebrew/bin/python3.11 -I -c "import json,sys; d=json.load(open(sys.argv[1]))['data']; print(min(c['created_utc'] for c in d) if len(d)==100 else '')" "$prev")
  [ -z "$before" ] && break
  f="$out/pullpush_comments_${id}_p$i.json"
  for t in 1 2 3 4; do
    curl -s -m 110 "https://api.pullpush.io/reddit/search/comment/?link_id=$id&size=100&sort=desc&sort_type=created_utc&before=$((before+1))" -o "$f"
    head -c 10 "$f" | grep -q data && break; sleep 10
  done
  head -c 10 "$f" | grep -q data || { echo "page $i failed"; break; }
  echo "page $i: $(/opt/homebrew/bin/python3.11 -I -c "import json,sys; print(len(json.load(open(sys.argv[1]))['data']))" "$f")"
  prev="$f"; i=$((i+1))
done
