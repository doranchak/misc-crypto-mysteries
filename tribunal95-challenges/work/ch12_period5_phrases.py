"""Challenge 12: is OFRBNINCDFBR (or the raw GYKWFOFERYWK) a period-5 polyalphabetic encryption of a
one- or two-word English phrase? A 5-periodic key leaves 7 independent checks on 12 letters, so
a random phrase passes with p ~ 26^-7; every pass is printed with its key.
Word list: Norvig count_1w (333k words), top 60k by frequency."""
import os, sys
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from ch12_lib import A, QW, atbash, qwerty_dec

WL = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, 'data', 'count_1w_top50k.txt')
TOP = int(sys.argv[2]) if len(sys.argv) > 2 else 60000
words = []
for i, line in enumerate(open(WL)):
    if i >= TOP: break
    w = line.split()[0].upper()
    if w.isalpha() and (len(w) > 1 or w in ('A', 'I')):
        words.append(w)
bylen = defaultdict(list)
for w in words:
    if len(w) <= 12: bylen[len(w)].append(w)

qe = lambda t: ''.join(QW[A.index(c)] for c in t)
texts = {'qw': qwerty_dec('GYKWFOFERYWK'), 'raw': 'GYKWFOFERYWK'}
for k in list(texts):
    texts[k + '_rev'] = texts[k][::-1]
OPS = {'dec': lambda c, p: (c - p) % 26, 'enc': lambda c, p: (p - c) % 26, 'beau': lambda c, p: (c + p) % 26}

def keysig(w, start, C, op):
    """class -> shift for word w placed at position start; None if inconsistent."""
    d = {}
    for j, ch in enumerate(w):
        i = start + j
        s = OPS[op](A.index(C[i]), A.index(ch))
        cl = i % 5
        if d.setdefault(cl, s) != s:
            return None
    return d

hits = []
for tn, C in texts.items():
    for op in OPS:
        for w in bylen[12]:
            d = keysig(w, 0, C, op)
            if d is not None:
                hits.append((tn, op, w, ''.join(A[d[c]] for c in range(5))))
        for L1 in range(1, 12):
            L2 = 12 - L1
            idx = defaultdict(list)
            for w2 in bylen[L2]:
                d2 = keysig(w2, L1, C, op)
                if d2 is None: continue
                idx[tuple(sorted(d2.items()))].append((w2, d2))
            # join: w1 must agree with w2 on shared classes
            groups = list(idx.items())
            for w1 in bylen[L1]:
                d1 = keysig(w1, 0, C, op)
                if d1 is None: continue
                for sig, lst in groups:
                    d2 = dict(sig)
                    if all(d1[c] == d2[c] for c in d1 if c in d2):
                        for w2, _ in lst:
                            full = {**d1, **d2}
                            hits.append((tn, op, w1 + ' ' + w2, ''.join(A[full[c]] if c in full else '?' for c in range(5))))
print(len(hits), 'hits')
for h in hits:
    print(*h)
