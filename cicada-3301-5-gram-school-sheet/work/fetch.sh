#!/bin/bash
# Fetch post, crossposts and comments from Arctic Shift (retry on timeouts).
OUT="$1"; mkdir -p "$OUT"
get() { # url file
  for i in 1 2 3 4 5 6; do
    curl -s --max-time 40 "$1" -o "$2.tmp"
    if [ -s "$2.tmp" ] && python3 -I -c "import json,sys;d=json.load(open(sys.argv[1]));sys.exit(0 if d.get('data') is not None else 1)" "$2.tmp" 2>/dev/null; then mv "$2.tmp" "$2"; echo "ok $2"; return; fi
    sleep 15
  done; echo "FAIL $2"; }
A=https://arctic-shift.photon-reddit.com/api
for id in ${IDS:-1ymrxxx 1ymrybv 1yms0gu 1yms1bj 1ymtdny}; do
  get "$A/posts/ids?ids=$id" "$OUT/post_$id.json"
  get "$A/comments/search?link_id=$id&limit=100" "$OUT/comments_$id.json"
done
get "$A/posts/search?author=matcks&limit=100" "$OUT/author_posts.json"
get "$A/comments/search?author=matcks&limit=100" "$OUT/author_comments.json"
