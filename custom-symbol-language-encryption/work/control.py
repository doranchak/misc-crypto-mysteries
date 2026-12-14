"""Planted controls: take 123-letter English windows from a text file, encrypt with a random
substitution onto 29 glyph numbers (26 letters, 3 extra homophones split from the commonest letters),
write cipher + truth files.  Usage: python3.11 -I control.py TEXT OUTDIR N SEED"""
import sys, re, random, os
txt, out, n, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(out, exist_ok=True)
raw = open(txt, encoding='utf-8', errors='replace').read()
letters = re.sub('[^a-z]', '', raw.lower())
rng = random.Random(seed)
for k in range(n):
    st = rng.randrange(100000, len(letters) - 200)
    p = letters[st:st + 123]
    syms = list(range(1, 30)); rng.shuffle(syms)
    key = {c: [syms[i]] for i, c in enumerate('abcdefghijklmnopqrstuvwxyz')}
    for j, c in enumerate('eta'):
        key[c].append(syms[26 + j])
    ct = [rng.choice(key[c]) for c in p]
    open(f'{out}/c{k}.txt', 'w').write(' '.join(map(str, ct)) + '\n')
    open(f'{out}/c{k}_rev.txt', 'w').write(' '.join(map(str, ct[::-1])) + '\n')
    open(f'{out}/t{k}.txt', 'w').write(p + '\n')
    open(f'{out}/t{k}_rev.txt', 'w').write(p[::-1] + '\n')
