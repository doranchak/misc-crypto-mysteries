#!/bin/zsh
# Stream the 2017 English Wikipedia XML dump through wikistrip into N parallel slipscan processes.
# Usage: run_wiki2017.sh RUN_DIR DUMP.xml.bz2 OUT_DIR [N]
R=$1; DUMP=$2; O=$3; N=${4:-8}
mkdir -p $O $R/fifo
outs=()
for i in $(seq 0 $((N-1))); do
  f=$R/fifo/w$i; rm -f $f; mkfifo $f; outs+=$f
  ( $R/slipscan $R/patterns.txt < $f > $O/wiki2017_$i.tsv.part && mv $O/wiki2017_$i.tsv.part $O/wiki2017_$i.tsv ) &
done
7zz x -so -mmt=8 "$DUMP" 2>/dev/null | $R/wikistrip wikipedia-2017 $outs 2> $O/wiki2017_strip.log
wait
echo WIKIDONE >> $O/wiki2017_strip.log
