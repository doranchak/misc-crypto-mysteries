#!/bin/sh
# How the sources in ../src were fetched (2026-12-17). Run from an empty scratch directory.
# Reddit (Arctic Shift archive; reddit.com itself blocks scripts):
curl -s "https://arctic-shift.photon-reddit.com/api/posts/ids?ids=nmst25" -o reddit-nmst25-post.json
curl -s "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=nmst25&limit=100" -o reddit-nmst25-comments.json
curl -s "https://arctic-shift.photon-reddit.com/api/posts/ids?ids=8kcpbu,cmeyw7,9qzxg2,iaao1t,kbh6vd" -o reddit-related-posts.json
curl -s "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=8kcpbu&limit=100" -o reddit-8kcpbu-comments.json
# (all of r/SecretZooLevel: posts/search and comments/search with subreddit=SecretZooLevel, sort=asc, paged by 'after')
# The Arizona Twine page (live copy == Wayback 2019-02-26 copy, byte for byte):
curl -s "https://crowscrowscrows.com/arizona/72O9N0YW85GR4DQ7JJ69IMD2B928AA6D/" -o arizona.html
curl -s "http://web.archive.org/web/20190226174115id_/https://crowscrowscrows.com/arizona/72O9N0YW85GR4DQ7JJ69IMD2B928AA6D/" -o arizona-wayback.html
curl -s "http://web.archive.org/web/20181220095958id_/https://www.crowscrowscrows.com/arizona/" -o wayback-20181220-arizona-root.html
# The Temple of No: itch.io build (May 2018) and GitHub history (2016 builds)
curl -s "https://html-classic.itch.zone/html/18397496/the-temple-of-no-universal/index.html" -o temple-of-no-itch-2018.html
curl -s "https://raw.githubusercontent.com/sno/the-temple-of-no/717211fd4c/index.html" -o temple-of-no-2016.html
# Game Detectives wiki page (raw wikitext)
curl -s "https://wiki.gamedetectives.net/index.php?title=Accounting%2B_ARG&action=raw" -o gamedetectives-accounting-plus-arg.wikitext
