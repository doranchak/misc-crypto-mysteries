"""Solver inputs for the real-photo transcription: real, reversed, 6 glyph shuffles, and planted
homophonic controls (same length 582, same 96 symbols) in each language whose text sample is given.
usage: make_inputs2.py OUTDIR lang=words.txt [lang=words.txt ...]"""
import json, os, random, re, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HERE + '/work2'); sys.path.insert(0, HERE + '/work')
from stats2 import seq
from stats import homophonic
out = sys.argv[1]; os.makedirs(out, exist_ok=True)
ids = {t: i for i, t in enumerate(sorted(set(seq)))}
w = lambda fn, s: open(os.path.join(out, fn), 'w').write(' '.join(map(str, s)) + '\n')
real = [ids[t] for t in seq]
w('real.txt', real); w('real_rev.txt', real[::-1])
rng = random.Random(5)
for k in range(6):
    s = real[:]; rng.shuffle(s); w(f'shuf{k}.txt', s)
for arg in sys.argv[2:]:
    lang, fn = arg.split('=')
    src = re.sub('[^a-z]', '', open(fn).read(20_000_000))
    for k in range(3):
        st = rng.randrange(0, len(src) - len(seq)); pt = src[st:st + len(seq)].upper()
        ct = homophonic(pt, len(ids), rng)
        w(f'ctrl_{lang}{k}.txt', ct); w(f'ctrl_{lang}{k}_rev.txt', ct[::-1])
        open(os.path.join(out, f'ctrl_{lang}{k}_truth.txt'), 'w').write(pt + '\n')
json.dump(ids, open(os.path.join(out, 'ids.json'), 'w'))
print(len(real), len(ids))
