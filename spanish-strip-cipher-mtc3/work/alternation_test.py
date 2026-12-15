"""Sequential-selection test: under cyclic ('sequential') homophone selection, the occurrences of two
homophones of the same letter strictly alternate. Count symbol pairs (both with >= MINC occurrences)
whose merged occurrence sequence alternates perfectly, versus random shuffles of the same ciphertext.
Usage: python3.11 -I alternation_test.py CIPHERFILE [MINC]"""
import random, sys
from collections import defaultdict

def alt_pairs(ct, minc):
    pos = defaultdict(list)
    for i, c in enumerate(ct):
        pos[c].append(i)
    syms = [s for s in pos if len(pos[s]) >= minc]
    out = []
    for i, a in enumerate(syms):
        for b in syms[i + 1:]:
            if abs(len(pos[a]) - len(pos[b])) > 1:
                continue
            m = sorted([(p, 0) for p in pos[a]] + [(p, 1) for p in pos[b]])
            if all(m[k][1] != m[k + 1][1] for k in range(len(m) - 1)):
                out.append((a, b, len(pos[a]), len(pos[b])))
    return out

ct = open(sys.argv[1]).read().split()
minc = int(sys.argv[2]) if len(sys.argv) > 2 else 3
real = alt_pairs(ct, minc)
print("real: %d alternating pairs (min count %d)" % (len(real), minc))
print(" ", sorted(real, key=lambda x: -(x[2] + x[3]))[:40])
rng = random.Random(1)
null = []
for _ in range(300):
    s = ct[:]; rng.shuffle(s); null.append(len(alt_pairs(s, minc)))
null.sort()
print("shuffle null: mean %.1f  median %d  95%% %d  max %d" % (sum(null) / len(null), null[150], null[284], null[-1]))
