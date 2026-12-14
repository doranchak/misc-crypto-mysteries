"""Planted spaced controls: 123-char English windows incl. word spaces (space -> its own symbol 99 fixed as '_'),
letters -> 28 symbols (two extra homophones for e,t).  Usage: python3.11 -I control_sp.py TEXT OUTDIR N SEED"""
import sys, re, random, os
txt, out, n, seed = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
os.makedirs(out, exist_ok=True)
raw = open(txt, encoding='utf-8', errors='replace').read().lower()
words = re.findall('[a-z]+', raw)
rng = random.Random(seed)
for k in range(n):
    st = rng.randrange(20000, len(words) - 100)
    p = ''
    i = st
    while len(p) < 123: p += words[i] + '_'; i += 1
    p = p[:123].rstrip('_')
    syms = list(range(1, 29)); rng.shuffle(syms)
    key = {c: [syms[i]] for i, c in enumerate('abcdefghijklmnopqrstuvwxyz')}
    key['e'].append(syms[26]); key['t'].append(syms[27]); key['_'] = [99]
    ct = [rng.choice(key[c]) for c in p]
    for tag, c, t in (('', ct, p), ('_rev', ct[::-1], p[::-1])):
        open(f'{out}/c{k}{tag}.txt', 'w').write(' '.join(map(str, c)) + '\n')
        open(f'{out}/t{k}{tag}.txt', 'w').write(t.replace('_', ' ') + '\n')
