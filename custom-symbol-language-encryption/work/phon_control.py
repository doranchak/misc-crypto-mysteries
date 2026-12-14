"""Phonetic planted controls: 123-phoneme windows from held-out text, phonemes -> 29 symbols by a random surjection.
Usage: python3.11 -I phon_control.py PHLMDIR OUTDIR N SEED [spaced]"""
import sys, random, os
d, out, n, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
spaced = len(sys.argv) > 5
os.makedirs(out, exist_ok=True)
ALPH = open(f'{d}/alph.txt').read()
lines = open(f'{d}/phon_test.txt').read().split('\n')
rng = random.Random(seed)
ph = [c for c in ALPH if c != '_']
for k in range(n):
    while True:
        ln = rng.choice(lines)
        s = ln if spaced else ln.replace('_', '')
        if len(s) > 200: break
    st = rng.randrange(0, len(s) - 130)
    p = s[st:st + 123].strip('_')
    syms = list(range(1, 30)); rng.shuffle(syms)
    order = ph[:]; rng.shuffle(order)
    key = {c: syms[i % 29] for i, c in enumerate(order)}
    key['_'] = 99
    ct = [key[c] for c in p]
    for tag, c, t in (('', ct, p), ('_rev', ct[::-1], p[::-1])):
        open(f'{out}/c{k}{tag}.txt', 'w').write(' '.join(map(str, c)) + '\n')
        open(f'{out}/t{k}{tag}.txt', 'w').write(t + '\n')
