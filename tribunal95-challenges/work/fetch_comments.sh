#!/bin/bash
D=/Users/doranchak/projects/github/misc-crypto-mysteries/tribunal95-challenges/src
mkdir -p $D/pullpush $D/arcticshift
for round in 1 2 3 4 5 6; do
  for id in q9z3ij qey5qw rtigu6 sausat sfnyyn sl5a14 ubkhos vgiata w6qu7j xbfwsh ymogf6 z5dahx; do
    f=$D/pullpush/com_$id.json
    if [ -s $f ] && grep -q '"data"' $f; then :; else
      curl -s -m 100 "https://api.pullpush.io/reddit/search/comment/?link_id=$id&size=100" -o $f.tmp && mv $f.tmp $f
      echo "pp r$round $id $(wc -c < $f) $(head -c 60 $f)"
    fi
    g=$D/arcticshift/com_$id.json
    if [ -s $g ] && grep -q '"data"' $g; then :; else
      curl -s -m 60 "https://arctic-shift.photon-reddit.com/api/comments/search?link_id=$id&limit=100" -o $g.tmp && mv $g.tmp $g
      echo "as r$round $id $(wc -c < $g) $(head -c 60 $g)"
    fi
    sleep 2
  done
  sleep 30
done
echo DONE
