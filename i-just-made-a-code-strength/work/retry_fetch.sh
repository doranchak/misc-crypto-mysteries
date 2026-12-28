#!/bin/bash
# Retry archive endpoints (Arctic Shift, PullPush, Wayback) until they answer.
OUT=/Users/doranchak/projects/github/misc-crypto-mysteries/i-just-made-a-code-strength/src/reddit
for round in $(seq 1 25); do
  echo "round $round $(date +%T)"
  if [ ! -s $OUT/as_comments.json ] || ! grep -q '"data"' $OUT/as_comments.json; then
    curl -s -m 60 "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=1g0c15g&limit=100" -o $OUT/as_comments.json
    head -c 80 $OUT/as_comments.json; echo
  fi
  if [ ! -s $OUT/as_comments_1g0bz1p.json ] || ! grep -q '"data"' $OUT/as_comments_1g0bz1p.json; then
    curl -s -m 60 "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=1g0bz1p&limit=100" -o $OUT/as_comments_1g0bz1p.json
  fi
  if [ ! -s $OUT/as_author_comments.json ] || ! grep -q '"data"' $OUT/as_author_comments.json; then
    curl -s -m 60 "https://arctic-shift.photon-reddit.com/api/comments/search?author=friendlyseraph&limit=100" -o $OUT/as_author_comments.json
  fi
  if [ ! -s $OUT/as_author_posts.json ] || ! grep -q '"data"' $OUT/as_author_posts.json; then
    curl -s -m 60 "https://arctic-shift.photon-reddit.com/api/posts/search?author=friendlyseraph&limit=100" -o $OUT/as_author_posts.json
  fi
  if [ ! -s $OUT/pp_comments.json ] || ! grep -q '"data"' $OUT/pp_comments.json; then
    curl -s -m 90 "https://api.pullpush.io/reddit/search/comment/?link_id=1g0c15g&size=100" -o $OUT/pp_comments.json
    head -c 80 $OUT/pp_comments.json; echo
  fi
  if [ ! -s $OUT/wb_cdx.json ] || grep -q 'Offline' $OUT/wb_cdx.json; then
    curl -s -m 60 "https://web.archive.org/cdx/search/cdx?url=reddit.com/r/codes/comments/1g0c15g*&matchType=prefix&output=json&limit=50" -o $OUT/wb_cdx.json
    curl -s -m 60 "https://web.archive.org/cdx/search/cdx?url=i.redd.it/5dchlysqavtd1.png&output=json" -o $OUT/wb_cdx_img1.json
    curl -s -m 60 "https://web.archive.org/cdx/search/cdx?url=i.redd.it/bygdg92c9vtd1.png&output=json" -o $OUT/wb_cdx_img2.json
    head -c 80 $OUT/wb_cdx.json; echo
  fi
  ok=1
  for f in as_comments.json as_author_comments.json; do grep -q '"data"' $OUT/$f || ok=0; done
  grep -q 'Offline' $OUT/wb_cdx.json && ok=0
  [ $ok = 1 ] && break
  sleep 60
done
echo finished
