#!/bin/zsh
# Slip scan of doranchak's corpus archive (/Volumes/Share/projects/zodiac/Documents/Corpora).
# The share reads at roughly 7-25 MB/s, so the big dumps are streamed and everything else is copied first.
#
# Usage: run_share.sh RUN_DIR PYTHON LOCAL_COPY_DIR
#   RUN_DIR (no parentheses in the path) holds slipscan, wikistrip, feed.py, patterns.txt; results go to RUN_DIR/out_share
#   PYTHON  has pyarrow;  LOCAL_COPY_DIR receives copies of the archive files (untrusted data, only read by feed.py)
# Gutenberg DVD / robot-harvest texts are scanned only where their ebook number is missing from the Hugging Face set:
# the lists gx/chunk_* are made from the DVD file list and the archive's all-files.txt (see the report).
R=$1; PY=$2; L=$3; SH=/Volumes/Share/projects/zodiac/Documents/Corpora; HERE=$(cd "$(dirname "$0")" && pwd)
O=$R/out_share; mkdir -p $O $R/fifo $L

# fan_one KIND NAME N PATH...  : feed.py KIND PATH... fanned out to N slipscan processes
fan_one() {
  local KIND=$1 NAME=$2 N=$3; shift 3; local outs=()
  for i in $(seq 0 $((N-1))); do
    local f=$R/fifo/${NAME}_$i; rm -f $f; mkfifo $f; outs+=$f
    ( $R/slipscan $R/patterns.txt < $f > $O/${NAME}_$i.tsv.part && mv $O/${NAME}_$i.tsv.part $O/${NAME}_$i.tsv ) &
  done
  FANOUT="$outs" $PY -I $R/feed.py $KIND "$@" 2> $O/${NAME}_feed.log
  wait
}

# 1. streamed: Wikipedia 2017 dump and Reddit monthly dumps
$HERE/run_wiki2017.sh $R $SH/wikipedia/enwiki-20170620-pages-articles.xml.bz2 $O 8
$HERE/run_stream.sh $R $PY reddit $SH/reddit_data/2015/RC_2015-01.bz2 reddit_2015-01 $O 6
for m in 01 02 03 04 05 06 07 08 09 10 11 12; do
  $HERE/run_stream.sh $R $PY reddit $SH/reddit_data/2010/RC_2010-$m.bz2 reddit_2010-$m $O 3
done

# 2. copied, then scanned
for f in "brown corpus.zip" Crown_CLOB.zip genesis.zip inaugural.zip 20_newsgroups.tar.gz Reuters21578-Apte-90Cat.tar.gz \
         Robin_Hobb_Assassins_Apprentice.txt for-shit/2206.zip "corpusdata.org samples" for-zkdecrypto-ngrams-stats-english \
         for-zkdecrypto-ngrams-stats-french for-zkdecrypto-ngrams-stats-german for-zkdecrypto-ngrams-stats-italian \
         for-zkdecrypto-ngrams-stats-spanish 2554.zip OANC_GrAF.zip 2011_04_02_enron_email_dataset/enron_mail_20110402.tgz \
         "DNC email leak/Emails.7z" "BookCorpus - bookcorpus.tar.bz2" "BookCorpus - books1.tar.gz" pgdvd042010.iso; do
  mkdir -p "$L/$(dirname "$f")"; [ -e "$L/$f" ] || cp -R "$SH/$f" "$L/$(dirname "$f")/"
done
mkdir -p $L/dnc_eml; (cd $L/dnc_eml && 7zz x -y "$L/DNC email leak/Emails.7z" > /dev/null)
fan_one books1 books1 6 "$L/BookCorpus - books1.tar.gz" &
fan_one bcorig bcorig 4 "$L/BookCorpus - bookcorpus.tar.bz2" &
fan_one bnc bnc 2 "$L/2554.zip" &
fan_one enron enron 2 "$L/2011_04_02_enron_email_dataset/enron_mail_20110402.tgz" &
fan_one eml dnc 1 "$L/dnc_eml" &
fan_one oanc oanc 1 "$L/OANC_GrAF.zip" &
wait
fan_one newsgroups newsgroups 1 "$L/20_newsgroups.tar.gz" &
fan_one reuters reuters 1 "$L/Reuters21578-Apte-90Cat.tar.gz" &
fan_one brown brown 1 "$L/brown corpus.zip" &
fan_one clob clob 1 "$L/Crown_CLOB.zip" &
fan_one corpusdata corpusdata 1 $L/corpusdata.org\ samples/*.zip &
fan_one nltkzip nltk 1 "$L/genesis.zip" "$L/inaugural.zip" &
TEXTSRC="Robin Hobb, Assassin's Apprentice" fan_one textfile hobb 1 "$L/Robin_Hobb_Assassins_Apprentice.txt" &
GUTSRC="Gutenberg texts (zkdecrypto n-gram folders)" fan_one gutzip gutextra_zk 1 $L/for-zkdecrypto-ngrams-stats-*/*.txt "$L/for-shit/2206.zip" &
wait

# 3. Gutenberg extras: DVD (mounted local copy) and robot harvest (read from the share), in chunks of 1,500 files
mkdir -p $R/iso; hdiutil attach -readonly -nobrowse -mountpoint $R/iso $L/pgdvd042010.iso > /dev/null
for c in $R/gx/chunk_*; do
  b=$(basename $c)
  case $b in chunk_dvd_*) src="Gutenberg DVD 2010"; name=gutextra_${b#chunk_};;
             chunk_robot_*) src="Gutenberg robot harvest"; name=gutextra_${b#chunk_};;
             *) src="zodiac-corpus"; name=zodiaccorpus;; esac
  echo "$c|$src|$name"
done | while IFS='|' read c src name; do
  ( GUTSRC="$src" $PY -I $R/feed.py gutzip $(cat $c) | $R/slipscan $R/patterns.txt > $O/$name.tsv.part && mv $O/$name.tsv.part $O/$name.tsv ) &
  while [ $(jobs -r | wc -l) -ge 4 ]; do sleep 1; done
done
wait
hdiutil detach $R/iso > /dev/null
echo SHAREDONE > $O/SHAREDONE
