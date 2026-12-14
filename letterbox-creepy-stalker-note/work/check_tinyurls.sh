#!/bin/zsh
# Where do the candidate TinyURLs point today, and what did the Wayback Machine see?
for u in nhl5k30 nhl6k41 nhl4k29 nhg5k30 nhg6k41 nhl6k4p mgk5j30; do
  echo "== tinyurl.com/$u"
  echo -n "  live: "; curl -s -o /dev/null -w "%{http_code} -> %{redirect_url}\n" https://tinyurl.com/$u
  echo "  wayback CDX:"; curl -s "https://web.archive.org/cdx/search/cdx?url=tinyurl.com/$u&limit=10" | sed 's/^/    /'
done
