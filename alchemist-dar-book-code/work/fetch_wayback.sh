#!/bin/bash
# usage: fetch_wayback.sh cdxfile outdir
out=$2; mkdir -p "$out"
while read ts url code rest; do
  [ "$code" = "200" ] || continue
  name=$(echo "$url" | sed 's#^https\?://[^/]*/##; s#[^A-Za-z0-9._-]#_#g')
  [ -z "$name" ] && name=index
  f="$out/$name.html"
  [ -s "$f" ] && continue
  curl -s -m 60 -L "https://web.archive.org/web/${ts}id_/${url}" -o "$f"
  if grep -q "Temporarily Offline" "$f" 2>/dev/null; then rm -f "$f"; sleep 20; fi
  sleep 1
done < "$1"
