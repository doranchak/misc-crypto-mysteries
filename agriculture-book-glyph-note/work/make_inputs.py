"""Write numeric solver inputs: real sequence, reversed, glyph shuffles, and planted English homophonic controls."""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from stats import seq, coarse, english_text, homophonic
out = sys.argv[1]
os.makedirs(out, exist_ok=True)
ids = {t: i for i, t in enumerate(sorted(set(seq)))}
cids = {t: i for i, t in enumerate(sorted(set(coarse)))}
w = lambda fn, s: open(os.path.join(out, fn), 'w').write(' '.join(map(str, s)) + '\n')
real = [ids[t] for t in seq]
w('real.txt', real); w('real_rev.txt', real[::-1]); w('coarse.txt', [cids[t] for t in coarse])
rng = random.Random(5)
for k in range(6):
    s = real[:]; rng.shuffle(s); w(f'shuf{k}.txt', s)
for k in range(3):
    pt = english_text(len(seq), rng); ct = homophonic(pt, len(ids), rng)
    w(f'ctrl{k}.txt', ct); open(os.path.join(out, f'ctrl{k}_truth.txt'), 'w').write(pt + '\n')
json.dump(ids, open(os.path.join(out, 'ids.json'), 'w'))
print(len(real), len(ids), len(cids))
