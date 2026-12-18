#!/bin/sh
# Re-runnable: for the Temple of No repository (github.com/sno/the-temple-of-no), list commits around the
# June 2016 release and report whether index.html (published build) and the-temple-of-no.tws (Twine source)
# contain the 'secret' passage / the first code. Downloads go to a temp dir, never into this folder.
OUT=${1:-/dev/stdout}
T=$(mktemp -d)
gh api "repos/sno/the-temple-of-no/commits?per_page=100" > "$T/commits.json"
{
echo "commit      date (UTC)            author            index.html:secret  tws:jtp7bnHy  message"
for c in 4b1603ccae abd7ea39ef d4caa0eb69 56a35b170c ee20a1d6a1 fdac59a906 717211fd4c 556cb6b3f6 f1b99038e1 b40df58c2f; do
  curl -s -o "$T/i.html" "https://raw.githubusercontent.com/sno/the-temple-of-no/$c/index.html"
  curl -s -o "$T/s.tws" "https://raw.githubusercontent.com/sno/the-temple-of-no/$c/the-temple-of-no.tws"
  meta=$(python3 -I -c "
import json,sys
for x in json.load(open('$T/commits.json')):
    if x['sha'].startswith('$c'):
        print(x['commit']['author']['date'], '|', x['commit']['author']['name'], '|', x['commit']['message'].splitlines()[0])")
  printf "%s  %-60s  html:%s  tws:%s\n" "$c" "$meta" "$(grep -c 'tiddler=\"secret\"' "$T/i.html")" "$(grep -c jtp7bnHy "$T/s.tws")"
done
} > "$OUT"
cp "$T/commits.json" "$(dirname "$0")/../src/temple-of-no-github-commits.json"
rm -rf "$T"
