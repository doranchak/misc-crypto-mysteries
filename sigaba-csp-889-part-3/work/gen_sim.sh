#!/bin/bash
# simulate random keys (seeded, same generator as exp2/test2) and run phase 1 on the TRUE config only;
# appends per-lane maxima for the genuine config to $OUT.lanes.bin
OUT=$1; S0=$2; S1=$3
PT=WHENUSINGACIPHERTHEORIGINALINFORMATIONISKNOWNASPLAINTEXTANDTHEENCRYPTEDFORMASCIPHERTEXTTHECIPHERTEXT
for s in $(seq $S0 $S1); do
  read KEY IDX < <(./mkkey $s)
  CT=$(./sgtool 889 e $KEY $PT)
  ./p1run lanes_32.txt $IDX $((IDX+1)) 1 $OUT $CT $PT 2>/dev/null
done
