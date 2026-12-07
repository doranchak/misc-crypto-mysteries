#!/bin/sh
# Scan every corpus (lyrics excluded) with abbrscan. Args: CORPUS_DIR OUT_DIR SCANNER MINSCORE
C=$1; O=$2; S=$3; M=$4; A=$(cd $(dirname $0) && pwd)
PY=/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/a9f2f8c8-5b8c-4f16-86b9-93b568bdf349/scratchpad/venv/bin/python
mkdir -p $O
jobs() {
  for f in $C/pg/*.parquet; do echo "pg $f pg_$(basename $f .parquet)"; done
  for f in $C/ao3/*.parquet; do echo "ao3 $f ao3_$(basename $f .parquet)"; done
  for f in $C/bible/*.txt; do echo "bible $f bible_$(basename $f .txt)"; done
  echo "imsdb $C/misc/imsdb.jsonl imsdb"; echo "creepy $C/misc/creepypastas.csv creepy"
  echo "poetryfound $C/misc/poetryfoundation.csv poetryfound"; echo "gpoetry $C/gutenberg-poetry-v001.ndjson.gz gpoetry"
}
for r in 0 1 2 3 4 5; do (gzip -dc $C/subs/en.txt.gz | $S $A/targets.tsv $M raw subtitles 6 $r > $O/subs_$r.tsv 2>/dev/null) & done
jobs | xargs -P 10 -L 1 sh -c '$0 -I '$A'/feed.py "$1" "$2" | '$S' '$A'/targets.tsv '$M' > '$O'/"$3".tsv 2>/dev/null' $PY
wait
echo done
