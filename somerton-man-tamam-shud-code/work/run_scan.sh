#!/bin/zsh
# Run the initial-letter scan over all English Gutenberg shards in parallel.
# Usage: ./run_scan.sh <shard-dir> <out-dir> <venv-python> <initscan-binary>
SH=$1; OUT=$2; PY=$3; BIN=$4; PAT=$(cd ../results && pwd)/patterns.tsv; FEED=$(pwd)/feed.py
mkdir -p $OUT
for f in $SH/*.parquet; do echo $f; done | xargs -P 12 -I{} zsh -c 'b=$(basename {} .parquet); "$0" -I "$1" {} | "$2" "$3" > "$4/scan_$b.tsv"' $PY $FEED $BIN $PAT $OUT
echo scan-done
