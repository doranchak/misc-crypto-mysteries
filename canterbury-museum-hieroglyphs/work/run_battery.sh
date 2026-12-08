#!/bin/sh
# Re-run the whole battery. Needs: words60k list, Latin Gutenberg text, filler sample, 30 English Bibles.
# usage: sh run_battery.sh WORDS60K LATIN_TXT BIBLE_DIR GUTENBERG_EN_DIR SCRATCH
set -e
W=$1; LAT=$2; BIB=$3; GUT=$4; S=$5
python3 battery.py "$W" "$LAT" indesign_filler_sample.txt "$BIB" battery_results.json
cc -O2 -o "$S/streamscan" streamscan.c
G=RKRRSMAROSAWTATROMOLWPTATRWMQWNTQWRKOMNRHL; GY=RKYSMAROSAWTATROMOLWPTATRWMQWNTQWRKOMNRHL
: > stream_results.txt
for g in $G $GY; do
  echo "glyphs $g" >> stream_results.txt
  printf "english_bibles30 " >> stream_results.txt; sed -E 's/\[[0-9]+:[0-9]+\]//g; /^###/d' "$BIB"/*.txt | "$S/streamscan" $g | tail -1 >> stream_results.txt
  printf "gutenberg_en_sample " >> stream_results.txt; cat "$GUT"/*.txt | "$S/streamscan" $g | tail -1 >> stream_results.txt
  printf "latin_gutenberg " >> stream_results.txt; "$S/streamscan" $g < "$LAT" | tail -1 >> stream_results.txt
  printf "lorem_cicero " >> stream_results.txt; "$S/streamscan" $g < latin_sources.txt | tail -1 >> stream_results.txt
  printf "indesign_filler " >> stream_results.txt; "$S/streamscan" $g < indesign_filler_sample.txt | tail -1 >> stream_results.txt
done
# planted control: 42 KJV letters at offset 1234567 under a random many-to-one map
python3 - "$BIB/KJV.txt" > "$S/plant.txt" <<'PY'
import sys,re,random
t=re.sub(r'[^a-z]','',re.sub(r'\[\d+:\d+\]|###.*','',open(sys.argv[1]).read()).lower())
rng=random.Random(3); m={c:rng.choice('ABCDEFGHIJKLM') for c in 'abcdefghijklmnopqrstuvwxyz'}
print(''.join(m[c] for c in t[1234567:1234567+42]))
PY
printf "control_kjv_offset_1234567 " >> stream_results.txt
sed -E 's/\[[0-9]+:[0-9]+\]//g; /^###/d' "$BIB/KJV.txt" | "$S/streamscan" "$(cat "$S/plant.txt")" | grep -E "^hit 1234567$|letters" | tr '\n' ' ' >> stream_results.txt
echo >> stream_results.txt
cat stream_results.txt
