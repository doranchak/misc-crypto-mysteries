"""Hidden-layer readings (acrostics, every n-th letter, black-cell coordinates...) and word coverage.

Run (from the report folder):  /opt/homebrew/bin/python3.11 -I work/hidden_layers.py
Writes results/hidden_layers.txt and results/hidden_layers.json.
Each reading gets a dictionary-coverage score: the most letters that can be covered by non-overlapping
English words of 4+ letters from the top 30,000 of Norvig's count_1w list. The same score is computed on
shuffles of the same letters, so a reading only counts if it beats its own shuffles.
"""
import json
import os
import random
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import ROWS_TXT, LETTERS, SEGMENTS, ROOT, HERE, ABC

rng = random.Random(316)
WORDS = [w.strip().upper() for w in open(os.path.join(HERE, 'words30k.txt'))]
D4 = set(w for w in WORDS if len(w) >= 4 and w.isalpha())
D3 = set(w for w in WORDS[:5000] if len(w) == 3 and w.isalpha())


def coverage(s, D=D4, lo=4, hi=12):
    n = len(s)
    best = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        b = best[i + 1]
        for L in range(lo, min(hi, n - i) + 1):
            if s[i:i + L] in D:
                b = max(b, L + best[i + L])
        best[i] = b
    return best[0]


def vs_shuffle(s, trials=2000, **kw):
    obs = coverage(s, **kw)
    L = list(s)
    ge = 0
    tot = 0
    for _ in range(trials):
        rng.shuffle(L)
        v = coverage(''.join(L), **kw)
        tot += v
        ge += v >= obs
    return obs, tot / trials, (ge + 1) / (trials + 1)


out, J = [], []


def P(*a):
    out.append(' '.join(str(x) for x in a))


readings = {}
readings['first letter of each row'] = ''.join(r[0] for r in ROWS_TXT)
readings['last letter of each row'] = ''.join(r.rstrip('#')[-1] for r in ROWS_TXT)
readings['first letter of each segment'] = ''.join(s[0] for s in SEGMENTS)
readings['last letter of each segment'] = ''.join(s[-1] for s in SEGMENTS)
before, after = [], []
for r in ROWS_TXT:
    for i, c in enumerate(r):
        if c == '#':
            if i > 0:
                before.append(r[i - 1])
            if i + 1 < len(r):
                after.append(r[i + 1])
readings['letter before each black cell'] = ''.join(before)
readings['letter after each black cell'] = ''.join(after)
blk = [(ri + 1, ci + 1) for ri, r in enumerate(ROWS_TXT) for ci, c in enumerate(r) if c == '#']
readings['black-cell column numbers as A=1'] = ''.join(ABC[c - 1] for _, c in blk)
readings['black-cell row numbers as A=1'] = ''.join(ABC[r - 1] for r, _ in blk)
readings['letters off the 10-key mash zone (not ASDFJKL/EIN)'] = ''.join(c for c in LETTERS if c not in 'ASDFJKLEIN')
readings['letters off the home row'] = ''.join(c for c in LETTERS if c not in 'ASDFGHJKL')
readings['home-row letters only'] = ''.join(c for c in LETTERS if c in 'ASDFGHJKL')
readings['letters without E, I, N'] = ''.join(c for c in LETTERS if c not in 'EIN')
W = max(len(r) for r in ROWS_TXT)
cols = [''.join(r[c] for r in ROWS_TXT if c < len(r) and r[c] != '#') for c in range(W)]
readings['columns, top to bottom'] = ''.join(cols)
readings['columns, bottom to top'] = ''.join(c[::-1] for c in cols)
readings['rows right to left'] = ''.join(r.replace('#', '')[::-1] for r in ROWS_TXT)
readings['boustrophedon'] = ''.join(r.replace('#', '')[::(1 if i % 2 == 0 else -1)] for i, r in enumerate(ROWS_TXT))
for n in range(2, 9):
    for o in range(n):
        readings[f'every {n}th letter from {o + 1}'] = LETTERS[o::n]

P(f'{"reading":52s} {"len":>4s} {"words4+":>7s} {"shuffles":>8s} {"p":>7s}')
for name, s in readings.items():
    obs, mu, p = vs_shuffle(s, trials=500 if name.startswith('every') else 2000)
    J.append(dict(reading=name, text=s, length=len(s), coverage=obs, shuffle_mean=mu, p=p))
    P(f'{name:52s} {len(s):4d} {obs:7d} {mu:8.2f} {p:7.4f}')
nsmall = sum(1 for j in J if j['p'] < 0.01)
P(f'readings with p < 0.01: {nsmall} of {len(J)} (about {0.01 * len(J):.1f} expected by chance)')
P()

# word coverage of the text itself against shuffles and bigram-Markov surrogates
nxt = defaultdict(list)
for s in SEGMENTS:
    for a, b in zip(s, s[1:]):
        nxt[a].append(b)


def surrogate():
    segs = []
    for s in SEGMENTS:
        x = [rng.choice(LETTERS)]
        while len(x) < len(s):
            x.append(rng.choice(nxt[x[-1]]) if nxt[x[-1]] else rng.choice(LETTERS))
        segs.append(''.join(x))
    return segs


for lo, D, lab in ((4, D4, '4+ letters'), (3, D3 | D4, '3+ letters')):
    obs = sum(coverage(s, D, lo) for s in SEGMENTS)
    sh, mk = [], []
    L = list(LETTERS)
    for _ in range(1000):
        rng.shuffle(L)
        st, i = [], 0
        for s in SEGMENTS:
            st.append(''.join(L[i:i + len(s)]))
            i += len(s)
        sh.append(sum(coverage(s, D, lo) for s in st))
        mk.append(sum(coverage(s, D, lo) for s in surrogate()))
    P(f'letters covered by English words ({lab}) inside the segments: observed {obs}; shuffled mean '
      f'{sum(sh)/len(sh):.1f} (max {max(sh)}); bigram-Markov surrogates mean {sum(mk)/len(mk):.1f} '
      f'(max {max(mk)}, share >= observed {sum(v >= obs for v in mk)/len(mk):.3f})')
    J.append(dict(reading=f'word coverage {lab}', coverage=obs, shuffle_mean=sum(sh) / len(sh),
                  markov_mean=sum(mk) / len(mk), markov_p=sum(v >= obs for v in mk) / len(mk)))
words_found = sorted({s[i:i + L] for s in SEGMENTS for L in range(4, 9) for i in range(len(s) - L + 1)
                      if s[i:i + L] in D4}, key=lambda w: (-len(w), w))
P('4+ letter dictionary words that occur in the segments:', ' '.join(words_found))
J.append(dict(reading='words found', words=words_found))

open(os.path.join(ROOT, 'results', 'hidden_layers.txt'), 'w').write('\n'.join(out) + '\n')
json.dump(J, open(os.path.join(ROOT, 'results', 'hidden_layers.json'), 'w'), indent=1)
print('\n'.join(l for l in out if not l.startswith('every') or 'p < 0.01' in l))
