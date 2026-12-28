"""Quagmire-II key recovery: for candidate alphabet keywords W, kappa = keyword alphabet(W);
key letter K_i = kappa[k_i + r]. Score K with letter 4-grams (en/la/it), print best."""
import sys, re, json, collections, unicodedata, numpy as np
line = open('../results/beam_best_line.txt').read().split()
k = np.array(list(map(int, line[line.index('key') + 1].split(','))))
Q = {l: np.fromfile(f'lm/{l}.nq4', dtype=np.float32) for l in ('en', 'la', 'it')}
def kwalpha(w, mode=0):
    seen = []
    for c in w:
        if c not in seen: seen.append(c)
    rest = [c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in seen]
    if mode == 1 and seen:   # continue alphabet after last keyword letter
        last = seen[-1]; rest = [c for c in rest if c > last] + [c for c in rest if c < last]
    return seen + rest
def score(K, l):
    a = np.array([ord(c) - 97 for c in K]); return float(Q[l][((a[:-3] * 26 + a[1:-2]) * 26 + a[2:-1]) * 26 + a[3:]].sum())
words = set()
for f in sys.argv[1:]:
    for w in open(f, encoding="utf-8", errors="ignore").read().split():
        w = re.sub('[^a-z]', '', unicodedata.normalize('NFKD', w.lower()))
        if 3 <= len(w) <= 40: words.add(w)
res = []
for w in words:
    for mode in (0, 1):
        kap = kwalpha(w, mode)
        for r in range(26):
            K = ''.join(kap[(x + r) % 26] for x in k)
            for l in ('en', 'la', 'it'):
                res.append((score(K, l), l, w, mode, r, K))
res.sort(reverse=True)
for x in res[:15]: print('%.1f %s kw=%s mode=%d r=%d %s' % x)
