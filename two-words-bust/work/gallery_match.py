"""Prove that the bust's hem carries the MOD-L gallery stream.
Loads the five gallery transcriptions from ../mod-l-challenge/results/transcription.json and, for each,
finds every stride s, offset o and digit map f with  image[(s*i + o) mod 28] = f(hem_core[i])  for all i,
where hem_core = hem slots 2..29 (left to right).  Also measures how unlikely such a match is by chance."""
import json, os
MODL = next(p for p in ('../mod-l-challenge', '../../mod-l-challenge') if os.path.isdir(p)), itertools, random
import numpy as np

H = json.load(open('results/hem_slots.json'))['digits']
CORE = H[2:30]
T = json.load(open(MODL + '/results/transcription.json'))
out = []
out.append('hem digits (32 slots, left to right, digit = depth level): ' + ''.join(map(str, H)))
out.append('hem core (slots 2-29):                                     ' + ''.join(map(str, CORE)))
out.append('pad digits: slots 0-1 = %s, slots 30-31 = %s' % (''.join(map(str, H[:2])), ''.join(map(str, H[30:]))))
def find(A, B):
    res = []
    for s in range(1, 28):
        if np.gcd(s, 28) != 1: continue
        for o in range(28):
            f = {}; ok = True
            for i in range(28):
                a, b = A[i], B[(s * i + o) % 28]
                if f.setdefault(a, b) != b: ok = False; break
            if ok and len(set(f.values())) == len(f):
                res.append((s, o, [f.get(d, '-') for d in range(4)]))
    return res
for name in ['gallery1_triangle', 'gallery2_star', 'gallery3_ring', 'gallery4_blob', 'gallery5_spiral']:
    B = T[name]['levels']
    r = find(CORE, B)
    out.append('%-18s %s   matches: %s' % (name, ''.join(map(str, B)), '; '.join('slot = %2d*i + %2d (mod 28), hem digit 0123 -> %s' % (s, o, ''.join(map(str, f))) for s, o, f in r) or 'none'))
# chance: shuffled hem cores (same digit counts) against the star
random.seed(7); trials = 20000; hits = 0
star = T['gallery2_star']['levels']
for _ in range(trials):
    c = CORE[:]; random.shuffle(c)
    hits += bool(find(c, star))
out.append('control: %d random shuffles of the hem core (same digit counts) matched the gallery star %d times' % (trials, hits))
# also: does any other 28-window of the 32 hem digits match?
for st in range(5):
    w = H[st:st + 28]
    out.append('window slots %d-%d vs star: %s' % (st, st + 27, 'match' if find(w, star) else 'no match'))
open('results/gallery_match.txt', 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
