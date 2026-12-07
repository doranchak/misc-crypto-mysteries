#!/bin/sh
# Z408 last-18 corpus scan (~2-3 minutes on 16 cores).
# Args: CORPUS_DIR CORPUS2_DIR RUN_DIR PYTHON
#   CORPUS_DIR  holds pg/ lyrics/ ao3/ bible/ misc/ subs/en.txt.gz gutenberg-poetry-v001.ndjson.gz
#   CORPUS2_DIR holds wiki/ bookcorpus/ (Hugging Face parquet)
#   RUN_DIR     scratch dir without special characters (xargs + sh -c break on parentheses)
#   PYTHON      an interpreter with pyarrow
C=$1; C2=$2; R=$3; PY=$4; A=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$R/out"
cc -O3 -o "$R/z18scan" "$A/z18scan.c" || exit 1
cp "$A/feed.py" "$R/"
cat > "$R/one.sh" <<EOS
#!/bin/sh
$PY -I $R/feed.py "\$1" "\$2" | $R/z18scan > $R/out/"\$3".tsv
EOS
chmod +x "$R/one.sh"
jobs() {
  for f in $C2/wiki/*.parquet; do echo "wiki $f wiki_$(basename $f .parquet)"; done
  for f in $C2/bookcorpus/*.parquet; do echo "bookcorpus $f bc_$(basename $f .parquet)"; done
  for f in $C/pg/*.parquet; do echo "pg $f $(basename $f .parquet)"; done
  for f in $C/lyrics/*.parquet; do echo "lyrics $f lyr_$(basename $f .parquet)"; done
  for f in $C/ao3/*.parquet; do echo "ao3 $f ao3_$(basename $f .parquet)"; done
  for f in $C/bible/*.txt; do echo "bible $f bible_$(basename $f .txt)"; done
  echo "imsdb $C/misc/imsdb.jsonl imsdb"; echo "creepy $C/misc/creepypastas.csv creepy"
  echo "poetryfound $C/misc/poetryfoundation.csv poetryfound"; echo "gpoetry $C/gutenberg-poetry-v001.ndjson.gz gpoetry"
}
(gzip -dc $C/subs/en.txt.gz | $R/z18scan -raw subtitles 2000 > $R/out/subs.tsv) &
jobs | xargs -P 15 -L 1 $R/one.sh
wait
echo finished > $R/out/ALLDONE
