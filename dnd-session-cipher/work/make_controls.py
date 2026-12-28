"""Make planted polyphonic controls the size of the D&D text (~158 letters, ~30 words, 14 cipher letters).
usage: python3.11 -I make_controls.py <en_corpus.txt> <outdir> [n=8] [nsym=14]"""
import sys, random, re, os
corp, outd = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 8
nsym = int(sys.argv[4]) if len(sys.argv) > 4 else 14
words = re.findall('[a-z]+', open(corp).read().lower())
FW = {'the','of','and','to','a','in','is','it','that','was','he','for','on','are','with','as','his','they','be','at'}
rng = random.Random(7)
os.makedirs(outd, exist_ok=True)
k = 0
while k < n:
    i = rng.randrange(len(words) - 60)
    w = []
    while sum(map(len, w)) < 158: w.append(words[i]); i += 1
    if sum(x in FW for x in w) < 0.2 * len(w): continue
    pt = ' '.join(w)
    used = sorted(set(pt.replace(' ', '')))
    if len(used) < nsym: continue
    syms = rng.sample('abcdefghijklmnopqrstuvwxyz', nsym)
    # surjective random map used-letters -> syms
    rng.shuffle(used)
    mp = {used[j]: syms[j] for j in range(nsym)}
    for u in used[nsym:]: mp[u] = rng.choice(syms)
    ct = ''.join(mp.get(c, c) for c in pt)
    open(f'{outd}/c{k}.txt', 'w').write(ct + '\n'); open(f'{outd}/t{k}.txt', 'w').write(pt + '\n')
    k += 1
print('made', n)
