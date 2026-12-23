#!/bin/zsh
# retry a CDX query until the archive answers (max ~20 tries)
out=$1; shift; url=$1
for i in {1..20}; do
  curl -s -m 150 "$url" > $out.tmp
  if ! grep -q "Temporarily Offline" $out.tmp; then mv $out.tmp $out; echo "ok $i"; exit 0; fi
  sleep 45
done
echo "gave up"
