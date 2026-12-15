#!/bin/zsh
# Run slipscan over the downloaded corpora in parallel.
# Usage: run_scan.sh RUN_DIR PYTHON PG_DIR LANG_DIR DL_DIR GPOETRY
#   RUN_DIR holds slipscan, feed.py, patterns.txt (a path without parentheses: xargs/sh -c break on them)
#   PG_DIR  = manu/project_gutenberg en parquet shards, LANG_DIR = other-language shards,
#   DL_DIR  = wiki/ bookcorpus/ lyrics/ ao3/ bible/ misc/ subs/en.txt.gz,  GPOETRY = gutenberg-poetry-v001.ndjson.gz
R=$1; PY=$2; PG=$3; LANG=$4; DL=$5; GP=$6
mkdir -p $R/out
cat > $R/one.sh <<EOS
#!/bin/sh
# one.sh KIND PATH NAME
[ -s $R/out/\$3.tsv ] && grep -q '^S' $R/out/\$3.tsv && exit 0
$PY -I $R/feed.py "\$1" "\$2" | $R/slipscan $R/patterns.txt > $R/out/\$3.tsv.part && mv $R/out/\$3.tsv.part $R/out/\$3.tsv
EOS
cat > $R/subs.sh <<EOS
#!/bin/sh
# subs.sh IDX MOD
gzip -dc $DL/subs/en.txt.gz | $R/slipscan $R/patterns.txt -raw subtitles 2000 \$2 \$1 > $R/out/subs_\$1.tsv.part && mv $R/out/subs_\$1.tsv.part $R/out/subs_\$1.tsv
EOS
chmod +x $R/one.sh $R/subs.sh
{
  for i in 0 1 2 3 4 5; do echo "SUBS $i 6"; done
  for f in $DL/wiki/*.parquet; do echo "wiki $f wiki_$(basename $f .parquet)"; done
  for f in $PG/*.parquet; do echo "pg $f pg_$(basename $f .parquet)"; done
  for f in $DL/bookcorpus/*.parquet; do echo "bookcorpus $f bco_$(basename $f .parquet)"; done
  for f in $DL/lyrics/*.parquet; do echo "lyrics $f lyr_$(basename $f .parquet)"; done
  for f in $DL/ao3/*.parquet; do echo "ao3 $f ao3_$(basename $f .parquet)"; done
  for f in $LANG/*.parquet; do echo "lang $f lang_$(basename $f .parquet)"; done
  for f in $DL/bible/*.txt; do echo "bible $f bible_$(basename $f .txt)"; done
  echo "imsdb $DL/misc/imsdb.jsonl imsdb"; echo "creepy $DL/misc/creepypastas.parquet creepy"
  echo "poetryfound $DL/misc/poetryfoundation.parquet poetryfound"; echo "gpoetry $GP gpoetry"
} > $R/jobs.txt
cat $R/jobs.txt | xargs -P 16 -L 1 zsh -c 'if [ "$0" = SUBS ]; then '$R'/subs.sh $1 $2; else '$R'/one.sh $0 $1 $2; fi'
echo ALLDONE > $R/out/ALLDONE
