#!/bin/zsh
# retry the thread-comment fetches (archives were timing out on 2026-12-21)
cd "$(dirname $0)/.."
for i in 1 2 3 4 5 6; do
  for lid in 1eapq8p 1eapnhf 1eaywob 1eapmkb; do
    [ -s src/pullpush/comments_$lid.json ] && grep -q '"data"' src/pullpush/comments_$lid.json && continue
    curl -s -m 90 "https://api.pullpush.io/reddit/search/comment/?link_id=$lid&size=100" -o src/pullpush/comments_$lid.json
  done
  [ -s src/pullpush/comments_ids.json ] && grep -q '"data"' src/pullpush/comments_ids.json || curl -s -m 90 "https://api.pullpush.io/reddit/search/comment/?ids=leoqfiw,lepwtzd,lencxfb" -o src/pullpush/comments_ids.json
  [ -s src/arctic-shift/comments_1eapq8p.json ] && grep -q '"data"' src/arctic-shift/comments_1eapq8p.json || curl -s -m 60 "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=1eapq8p&limit=100" -o src/arctic-shift/comments_1eapq8p.json
  ok=$(grep -l '"data"' src/pullpush/comments_*.json src/arctic-shift/*.json 2>/dev/null | wc -l)
  echo "round $i ok-files $ok"
  [ $ok -ge 5 ] && break
  sleep 60
done
