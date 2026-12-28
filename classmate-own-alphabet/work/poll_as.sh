#!/bin/zsh
# Poll Arctic Shift (down with "Technical difficulties" on 2026-12-21) for the post and its comments
cd "$(dirname $0)/.."
for i in {1..40}; do
  curl -s -m 60 "https://arctic-shift.photon-reddit.com/api/posts/ids?ids=1s5dhd1" -o results/_as_post.json
  if grep -q '"title"' results/_as_post.json; then
    mv results/_as_post.json src/arctic-shift/post.json
    sleep 3
    curl -s -m 90 "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=1s5dhd1&limit=100&sort=asc" -o src/arctic-shift/comments.json
    echo "ok at try $i $(date)"; exit 0
  fi
  sleep 120
done
echo "gave up $(date)"
