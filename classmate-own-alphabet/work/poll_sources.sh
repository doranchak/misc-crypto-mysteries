#!/bin/zsh
# Poll Arctic Shift and Wayback CDX until they answer (both were down 2026-12-21)
cd "$(dirname $0)/.."
for i in {1..30}; do
  curl -s -m 60 "https://arctic-shift.photon-reddit.com/api/posts/ids?ids=1s5dhd1" -o results/_as_post.json
  if grep -q '"title"' results/_as_post.json; then mv results/_as_post.json src/arctic-shift/post.json; echo "AS post ok at try $i"; fi
  curl -s -m 60 "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=1s5dhd1&limit=100&sort=asc" -o results/_as_comments.json
  if grep -q '"body"' results/_as_comments.json; then mv results/_as_comments.json src/arctic-shift/comments.json; echo "AS comments ok at try $i"; fi
  curl -s -m 60 "https://web.archive.org/cdx/search/cdx?url=reddit.com/r/Cipher/comments/1s5dhd1*&output=json" -o results/_cdx.json
  if head -c 1 results/_cdx.json | grep -q '\['; then mv results/_cdx.json results/wayback_cdx.json; echo "CDX ok at try $i"; fi
  if [[ -f src/arctic-shift/post.json && -f src/arctic-shift/comments.json ]] || [[ -f results/wayback_cdx.json && -f src/arctic-shift/post.json ]]; then echo done; exit 0; fi
  if [[ -f results/wayback_cdx.json ]]; then echo "have cdx"; exit 0; fi
  sleep 90
done
echo gave-up
