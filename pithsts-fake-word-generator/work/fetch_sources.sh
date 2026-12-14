#!/bin/sh
# Re-download every source used in this report (run from the work/ folder).
# reddit.com itself is blocked here; the post comes from the Arctic Shift / Pullpush archives.
set -e
mkdir -p data ../img
AS=https://arctic-shift.photon-reddit.com/api
# the post (r/Decoders umg3a1, u/Glittering-Fold4500, 2022-05-10) and its (empty) comment thread
curl -s "$AS/posts/ids?ids=umg3a1"                      -o data/post_umg3a1.json
curl -s "$AS/comments/search?link_id=umg3a1&limit=100"  -o data/comments_umg3a1.json
# the three image-only "help me" posts made 3-10 minutes earlier (auto-removed: no text)
for id in umfxmu umfxqo umg1br o9d1c3; do
  curl -s "$AS/posts/ids?ids=$id"                       -o data/post_$id.json
  curl -s "$AS/comments/search?link_id=$id&limit=100"   -o data/comments_$id.json
done
# OP history around the post
curl -s "$AS/posts/search?author=Glittering-Fold4500&limit=100&after=2021-06-01&before=2023-01-01" -o data/op_posts_2021-2022.json
curl -s "$AS/comments/search?author=Glittering-Fold4500&limit=100&after=2022-02-01&before=2022-09-01" -o data/op_comments_2022.json
# the image (all three image posts carry the byte-identical PNG, md5 7fbd3dfce59521a4ad07aba1260067cd)
curl -s https://i.redd.it/9y3n26eyqmy81.png -o ../img/9y3n26eyqmy81.png
# the word list behind randomwordgenerator.com's "Fake Word Generator"
curl -s "https://randomwordgenerator.com/json/fake-words.json?v=cc1" -o data/fake-words-current.json
# Wayback copies of the same list: Nov 2021 and 27 May 2022 (17 days after the post); stored gzip -> gunzip
curl -s "http://web.archive.org/web/20211103172154id_/https://randomwordgenerator.com/json/fake-words.json" | gunzip -c > data/fake-words-wayback-20211103172154.json
curl -s "http://web.archive.org/web/20220527001547id_/https://randomwordgenerator.com/json/fake-words.json" | gunzip -c > data/fake-words-wayback-20220527001547.json
curl -s --compressed "http://web.archive.org/web/20220516093149id_/https://randomwordgenerator.com/fake-word.php" -o data/fake-word-page-wayback-20220516.html
# Norvig unigram counts (top 50k kept) for the pseudo-word controls
[ -f data/count_1w_top50k.txt ] || curl -s https://norvig.com/ngrams/count_1w.txt | head -50000 > data/count_1w_top50k.txt
