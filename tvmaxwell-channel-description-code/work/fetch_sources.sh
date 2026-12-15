#!/bin/sh
# Re-fetch the raw sources used by the report (run from this work/ folder).
# Reddit is blocked for curl, so archives are used: Arctic Shift + pullpush.
# Outputs go to ../src/raw/ (the compact copies in ../src/ were made from these).
set -e
mkdir -p ../src/raw ../src/raw/wayback
AS=https://arctic-shift.photon-reddit.com/api
PP=https://api.pullpush.io/reddit/search

# 1. All copies of the post (4 live copies + 2 removed r/codes attempts)
curl -s "$AS/posts/ids?ids=buo6nm,buu5ig,bv2l7d,bvdjkc,buu1d8,buypi0" -o ../src/raw/posts.json
curl -s "$AS/posts/search?author=WealthyandHealthy&limit=100&after=2019-05-01&before=2019-09-01" -o ../src/raw/author_posts_2019.json

# 2. All comments of every copy (Arctic Shift answers "Timeout" when hammered: sleep between calls)
for id in buo6nm buu5ig bv2l7d bvdjkc buu1d8 buypi0; do
  sleep 3
  curl -s "$PP/comment/?link_id=$id&size=100" -o ../src/raw/pp_comments_$id.json
done

# 3. r/Tvmaxwell fan subreddit (posts; comments are paged with before=<epoch>)
curl -s "$AS/posts/search?subreddit=Tvmaxwell&limit=100&sort=asc" -o ../src/raw/tvmax_posts.json
curl -s "$PP/comment/?subreddit=Tvmaxwell&size=100&sort=desc" -o ../src/raw/tvmax_comments_page1.json

# 4. Wayback captures of the channel page (the description is in <meta name="description">)
curl -s "http://web.archive.org/cdx/search/cdx?url=youtube.com/user/TVMaxwell*&output=json&limit=500&from=2018&to=2021" -o ../src/raw/cdx_user.json
curl -s "http://web.archive.org/cdx/search/cdx?url=youtube.com/channel/UCpCJYMmGNdnrW-8EFXkS6jg*&output=json&limit=500&from=2018&to=2021" -o ../src/raw/cdx_chan.json
for ts in 20190118014321 20190520090424 20190806103807 20190905103029 20191206225345 20200201080222; do
  sleep 1
  curl -sL "https://web.archive.org/web/${ts}id_/https://www.youtube.com/user/TVMaxwell" -o ../src/raw/wayback/ch_$ts.html
done
for ts in 20190820001435 20200411171821 20201014235609; do
  sleep 1
  curl -sL "https://web.archive.org/web/${ts}id_/https://www.youtube.com/channel/UCpCJYMmGNdnrW-8EFXkS6jg" -o ../src/raw/wayback/chid_$ts.html
done

# 5. Live channel (description now "Max Forrest / 10.10.1995") and a few video descriptions (credits format)
curl -sL "https://www.youtube.com/channel/UCpCJYMmGNdnrW-8EFXkS6jg/about" -o ../src/raw/yt_about_now.html
for v in MQCNhSGtZ9U u1OSdhnZlJ0 mG8n6N8rb58 NfKDwO3mK88 DORLNFBXqJ8 tSrH-6YUf1g; do
  sleep 1
  curl -sL "https://www.youtube.com/watch?v=$v" -o ../src/raw/watch_$v.html
done

# 6. Reference texts for the statistics (public)
curl -sL "https://www.gutenberg.org/cache/epub/1661/pg1661.txt" -o ../src/raw/pg1661.txt
curl -sL "https://raw.githubusercontent.com/first20hours/google-10000-english/master/google-10000-english-no-swears.txt" -o ../src/raw/google-10000-english-no-swears.txt
