#!/usr/bin/env python3
"""Calibration: which transposition conventions with the two keys give readable text?
Tries the 'row-column-row' block permutation (the published solution) and the
classic columnar transposition (write rows, read columns) in every combination
and key order, scoring each result with an English quadgram-free letter test
(count of common English words found).  Prints only scores/settings.
Writes ../results/variants_log.txt
"""
import os, sys, json, itertools
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from decrypt import CODES, KEY1, KEY2, order, rcr_decrypt

WORDS = ['THIS', 'SERIES', 'MAKES', 'PIECE', 'SCALE', 'MAP', 'ISLAND', 'HERE', 'ARE',
         'THE', 'COORDINATES', 'FOR', 'FROM', 'SEASON', 'OF']


def col_decrypt(ct, key):
    """Classic columnar: plaintext written in rows of len(key), columns read out in
    key (alphabetical) order.  Decrypt handles an irregular last row."""
    w = len(key); n = len(ct); rows, extra = divmod(n, w)
    rank = order(key)
    lens = [rows + (1 if i < extra else 0) for i in range(w)]
    cols = [None] * w; p = 0
    for r in range(w):
        i = rank.index(r)
        cols[i] = ct[p:p + lens[i]]; p += lens[i]
    return ''.join(cols[i][j] for j in range(rows + 1) for i in range(w) if j < len(cols[i]))


def score(t):
    t = t.replace('\\', '').replace('/', '')
    return sum(t.count(w) for w in WORDS)


ops = {'rcr': rcr_decrypt, 'col': col_decrypt}
ct = ''.join(CODES)
log = []
for (o1, f1), (o2, f2) in itertools.product(ops.items(), repeat=2):
    for ka, kb, lab in [(KEY1, KEY2, 'key1 then key2'), (KEY2, KEY1, 'key2 then key1')]:
        try:
            out = f2(f1(ct, ka), kb)
        except Exception as e:
            log.append(f'{o1}+{o2} {lab}: error {e}'); continue
        log.append(f'{o1}+{o2} {lab}: word-hits={score(out)}')
# single-stage only
for o, f in ops.items():
    for k, lab in [(KEY1, 'key1'), (KEY2, 'key2')]:
        log.append(f'{o} single {lab}: word-hits={score(f(ct, k))}')
# reference: plaintext itself
sol = json.load(open(os.path.join(HERE, '..', 'results', 'solution.json')))
log.append(f'reference plaintext: word-hits={score(sol["plaintext"])}')
# random-key controls for the rcr+rcr convention (same widths 32 and 10)
import random
random.seed(1)
hits = []
for _ in range(20000):
    k1 = random.sample(range(32), 32); k2 = random.sample(range(10), 10)
    m = rcr_decrypt(ct, k1); out = rcr_decrypt(m, k2)
    hits.append(score(out))
log.append(f'random rcr+rcr keys (n=20000): max word-hits={max(hits)}, mean={sum(hits)/len(hits):.2f}')
open(os.path.join(HERE, '..', 'results', 'variants_log.txt'), 'w').write('\n'.join(log) + '\n')
print('\n'.join(log))
