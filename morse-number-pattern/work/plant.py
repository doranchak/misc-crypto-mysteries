import sys, random
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from lm import *
import time
lm = LM(corpus())
pt = "THE QUICK MESSAGE WAS HIDDEN IN THE NUMBERS SO THAT NOBODY COULD READ IT WITHOUT THE KEY AND A LITTLE WORK"
rnd = random.Random(5); perm = list(range(1, 27)); rnd.shuffle(perm)
seq = [0 if c == ' ' else perm[ord(c) - 65] for c in pt]
t0 = time.time()
for seed in range(4):
    sc, k = anneal(lm, seq, 20000, seed)
    print(round(sc, 1), text(seq, k))
print('true', round(lm.score_ids([0 if c == ' ' else ord(c) - 64 for c in pt]), 1), time.time() - t0)
