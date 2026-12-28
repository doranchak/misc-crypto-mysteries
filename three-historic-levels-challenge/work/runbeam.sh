#!/bin/bash
# runbeam.sh ct lang B NA total tag [truth] : beam search over all anchor arrangements, split over NP processes
mkdir -p runs; ct=$1; lang=$2; B=$3; NA=$4; tot=$5; tag=$6; tr=$7; np=${NP:-12}; per=$(( (tot + np - 1) / np ))
for i in $(seq 0 $((np-1))); do a=$((i*per)); b=$(( (i+1)*per )); [ $b -gt $tot ] && b=$tot; [ $a -ge $tot ] && break
  CONN=1 USEPOS=1 ./beam $ct lm/$lang $B $NA $a $b $tr > runs/beam_${tag}_$i.txt &
done; wait
echo "== $tag"; cat runs/beam_${tag}_*.txt | sort -k$((NA+5)) -g -r | head -3 | cut -c1-90
