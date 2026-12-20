# Calibrate repeated n-gram counts for English passages (same length) with random substitution noise
import random, collections, os
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus_test", "pg1900_typee.txt")).read()
letters = ''.join(c for c in src.lower() if 'a' <= c <= 'z')
def reps(s, n):
    c = collections.Counter(tuple(s[i:i + n]) for i in range(len(s) - n + 1)); return sum(v - 1 for v in c.values() if v > 1)
N = 723
for noise in [0.0, 0.1, 0.2, 0.3]:
    row = {n: [] for n in range(3, 7)}
    for k in range(50):
        rng = random.Random(k); st = rng.randrange(0, len(letters) - N)
        s = [c if rng.random() >= noise else chr(97 + rng.randrange(26)) for c in letters[st:st + N]]
        for n in row: row[n].append(reps(s, n))
    print(f"noise {noise:.1f}: " + '  '.join(f"{n}-grams {sum(v)/len(v):5.1f} (min {min(v)})" for n, v in row.items()))
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from variants import canonical
seq = canonical()
print('real transcription: ' + '  '.join(f"{n}-grams {reps(seq, n)}" for n in range(3, 7)))
