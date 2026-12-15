#!/bin/zsh
# Fetch Reddit posts + comments for Somerton-code threads from Arctic Shift (relative paths; run from work/)
IDS=(86m7s7 k9kr68 ngd5ws 1pfwcoz 1qdnscc 1u2a1c6 1qdeqhq 1qdeuu9 1qfpy7f 1rbstbq 1rbtoqs 11et2k f6wu5 1jgmeoe 1r9towu 1pj6sv 1mfixfe 1pfvrke 1s38aa3 1wtpo64 1hbiur 1qy3qp 7t5y6s 7uoptn 7uszg5 1tzo3zp 1ram5jl 1rdglts 1s389y7 1wtpjo0 2exl5e 922gfp c2ql79)
mkdir -p ../src/reddit
for id in $IDS; do
  [ -s ../src/reddit/post_$id.json ] || { curl -s "https://arctic-shift.photon-reddit.com/api/posts/ids?ids=$id" -o ../src/reddit/post_$id.json; sleep 1; }
  [ -s ../src/reddit/comments_$id.json ] || { curl -s "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=$id&limit=100" -o ../src/reddit/comments_$id.json; sleep 1; }
done
