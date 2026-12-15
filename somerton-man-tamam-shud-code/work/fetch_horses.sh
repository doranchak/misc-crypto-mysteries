#!/bin/zsh
# re-fetch Wikipedia race-winner pages that hit the API rate limit (run from work/)
cd ../src/horses
for f in *.json; do
  head -c 1 $f | grep -q '{' && continue
  p=${f%.json}; p=${p//__/._}; 
  case $f in C__F__Orr_Stakes.json) p="C._F._Orr_Stakes";; Queen_Elizabeth_Stakes__ATC_.json) p="Queen_Elizabeth_Stakes_(ATC)";; esac
  curl -s -m 60 -A "misc-crypto-mysteries research script" "https://en.wikipedia.org/w/api.php?action=parse&page=$p&redirects=1&prop=wikitext&format=json&formatversion=2" -o "$f"
  sleep 5
done
