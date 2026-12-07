"""Calibrate the slip decoder: best score reachable with a budget of k slips, for
genuine Zodiac English (with simulated 2% slips), for filler, and for the last 18."""
import sys, os, json, random, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
from slipdec import decode
random.seed(1969)
NS = int(os.environ.get('NS', 150)); KMAX = 6
letters_raw = open(os.path.join(HERE, '..', '..', 'zodiac-z32-cipher', 'data', 'zodiac-letters-combined.txt')).read().upper()
words = re.findall(r"[A-Z']+", letters_raw)
words = [w.replace("'", '') for w in words]
# drop the embedded Z408/Z340 solutions if present (find by their opening words)
txt = ' '.join(words)
for cut in ('I LIKE KILLING PEOPLE', 'I HOPE YOU ARE HAVING LOTS OF FUN'):
    k = txt.find(cut)
    if k >= 0: txt = txt[:k] + txt[k+600:]
words = txt.split()
starts = [i for i in range(len(words))]
def genuine():
    while True:
        i = random.choice(starts); s = ''.join(words[i:i+12])
        if len(s) >= 18: break
    s = list(s[:18]); nsl = 0
    for j in range(18):
        if random.random() < 0.02:
            s[j] = random.choice([c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c != s[j]]); nsl += 1
    return ''.join(s), nsl
def filler_uniform():
    return ''.join(KEY[random.choice(SYMS)] for _ in range(18))
def frag():
    out = ''
    while len(out) < 18:
        L = random.choice([1, 2, 2, 3, 3, 4]); j = random.randrange(0, 390 - L)
        out += BODY_P[j:j+L]
    return out[:18]
sets = {'genuine Zodiac text + 2% slips': [genuine()[0] for _ in range(NS)],
        'filler: random key symbols': [filler_uniform() for _ in range(NS)],
        'filler: copied 1-4 symbol fragments': [frag() for _ in range(NS)]}
def curve(t):
    r = decode(t, KMAX)
    return [r[k][0] if k in r else None for k in range(KMAX + 1)]
res = {'target': curve(LASTP), 'target17': curve(LASTP[1:]), 'sets': {}}
print('target', res['target'])
for name, xs in sets.items():
    cs = [curve(x) for x in xs]
    res['sets'][name] = cs
    for k in range(KMAX + 1):
        v = sorted((c[k] if c[k] is not None else -999) for c in cs)
        print(f'{name:38s} k={k} median={v[len(v)//2]:7.1f}  frac>=target={sum(x >= (res["target"][k] or -999) for x in v)/len(v):.2f}')
json.dump(res, open(os.path.join(HERE, 'results', 'slip_nulls.json'), 'w'))
