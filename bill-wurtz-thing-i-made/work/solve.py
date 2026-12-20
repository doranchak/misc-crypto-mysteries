"""Crib-free check: solve the sheet's clearly spaced glyph words as a simple
substitution using only the printed clue '+ = E' and an English word list
(Norvig count_1w, top 50k). Prints scores and keys only.
Run: python3.11 -I work/solve.py  (from the report folder)"""
import json, math, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
T = json.load(open(ROOT / 'results/transcription.json'))
freq = {}
for line in open(ROOT / 'work/count_1w_top50k.txt'):
    w, c = line.split()
    if w.isalpha(): freq[w.upper()] = int(c)
TOT = sum(freq.values())

# words whose spacing is clear on the sheet (left signature, "Created by", caption)
clean = []
for L in T['lines']:
    if L['id'] in ('L1', 'L2', 'L3', 'R1', 'R2', 'U1', 'U2'):
        for w in L['words']:
            cw = tuple(g['cls'] for g in w if g['cls'] not in ('dash', 'latin_a', 'blackout'))
            if cw: clean.append(cw)
uniq = sorted(set(clean), key=lambda w: -len(w))
print('clean cipher words:', len(clean), 'distinct:', len(uniq), [len(w) for w in uniq])

def pattern(seq):
    m = {}; return tuple(m.setdefault(x, len(m)) for x in seq)
cands = {}
for w in uniq:
    p = pattern(w)
    cands[w] = [d for d in freq if len(d) == len(w) and pattern(d) == p
                and all(d[i] == 'E' for i, g in enumerate(w) if g == 'plus')
                and all(d[i] != 'E' for i, g in enumerate(w) if g != 'plus')]
    top = sorted(cands[w], key=lambda d: -freq[d])
    print(f'  {len(w)}-glyph word: {len(cands[w])} dictionary words fit its letter pattern with + = E;',
          'all:' if len(top) <= 6 else 'commonest:', ' '.join(top[:6]))

sols = []
def bt(i, key, inv, score):
    if i == len(uniq):
        sols.append((score, dict(key))); return
    w = uniq[i]
    for d in cands[w]:
        k2, v2, ok = dict(key), dict(inv), True
        for g, ch in zip(w, d):
            if k2.get(g, ch) != ch or v2.get(ch, g) != g: ok = False; break
            k2[g] = ch; v2[ch] = g
        if ok: bt(i + 1, k2, v2, score + math.log(freq[d] / TOT) * clean.count(w))
bt(0, {'plus': 'E'}, {'E': 'plus'}, 0.0)
sols.sort(key=lambda t: -t[0])
print('consistent full solutions:', len(sols))
out = []
for s, k in sols[:5]:
    print(f'  score {s:8.1f}  key', ' '.join(f'{T["classes"][g][0]}={c}' for g, c in sorted(k.items(), key=lambda t: t[1])))
    out.append({'score': round(s, 2), 'key': k})
if len(sols) > 1:
    print('margin best - second:', round(sols[0][0] - sols[1][0], 2))
json.dump({'n_solutions': len(sols), 'top': out,
           'n_candidates': {' '.join(w): len(cands[w]) for w in uniq}},
          open(ROOT / 'results/solve_wordpattern.json', 'w'), indent=1)

# how many distinct readings each word gets across all consistent solutions
from collections import Counter
print('readings per word across all', len(sols), 'solutions:')
for w in uniq:
    c = Counter(''.join(k[g] for g in w) for _, k in sols)
    print(f'  {len(w)}-glyph word: {len(c)} distinct;', 'top:', ' '.join(f'{r}({n})' for r, n in c.most_common(4)))
