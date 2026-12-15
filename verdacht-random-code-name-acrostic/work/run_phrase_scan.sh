#!/bin/sh
# usage: sh run_phrase_scan.sh <python-with-pyarrow> <outdir> <corpus-parquet-or-gz> [...]
# Scans parquet files with phrase_scan.py (8 at a time) and OpenSubtitles en.txt.gz with grep.
PY="$1"; OUT="$2"; shift 2
HERE=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$OUT"
for f in "$@"; do
  case "$f" in
    *.parquet) echo "$f" ;;
  esac
done | xargs -P 8 -I{} sh -c '"$0" -I "$1"/phrase_scan.py "$2" "$3"/hits_$(echo "$2" | tr / _).tsv' "$PY" "$HERE" {} "$OUT" > "$OUT/counts.txt"
for f in "$@"; do
  case "$f" in
    *.txt.gz)
      # fixed-string prefilter (fast), then the same patterns as phrase_scan.py on the few survivors
      gzip -dc "$f" | LC_ALL=C grep -i -n -F -e "people disappear" -e "father said that day" > "$OUT/subs_prefilter.txt"
      LC_ALL=C grep -i -E "people disappear.{0,60}(father|dad)|father said that day" "$OUT/subs_prefilter.txt" > "$OUT/hits_subs.txt"
      echo "subs: lines with 'people disappear' or 'father said that day': $(wc -l < "$OUT/subs_prefilter.txt" | tr -d ' '); matching A/B-style pattern: $(wc -l < "$OUT/hits_subs.txt" | tr -d ' ')" >> "$OUT/counts.txt" ;;
  esac
done
echo done >> "$OUT/counts.txt"
