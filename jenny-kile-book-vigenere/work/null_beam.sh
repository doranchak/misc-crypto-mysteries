#!/bin/zsh
# Null control: same beam search on random ciphertexts with the same word lengths.
# usage: zsh null_beam.sh <lm5.npz>   (run from work/)
for seed in 1 2 3 4 5 6 7 8; do
  ct=$(python3 -I -c "
import random; random.seed($seed)
print(' '.join(''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(n)) for n in [7,4,4,3,6,2,1,4,3,4,11]))")
  best=$(/opt/homebrew/bin/python3.11 -I runkey_beam.py $1 count_1w_top50k.txt 5000 1.0 0 "$ct" | grep '^slot 10' | awk '{print $5}')
  echo "null seed $seed best final score $best"
done
