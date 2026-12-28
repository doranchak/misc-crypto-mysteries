"""Letter predictability per column: P(letter | word length, position in word) from a corpus."""
import sys, re, json, math, collections, unicodedata, numpy as np, os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ctf, corpus, out = sys.argv[1], sys.argv[2], sys.argv[3]
lines = open(ctf).read().split('\n'); y = list(map(int, lines[0].split())); wl = list(map(int, lines[1].split()))
s = unicodedata.normalize('NFKD', open(corpus, encoding='utf-8', errors='ignore').read()[:20000000].lower())
s = re.sub(r"['’]", '', ''.join(c for c in s if not unicodedata.combining(c)))
words = re.findall(r'[a-z]+', s)
cnt = collections.defaultdict(lambda: np.ones(26) * 0.1)
for w in words:
    L = min(len(w), 12)
    for q, ch in enumerate(w):
        key = (L, q if q < 3 else (q - len(w) if len(w) - q <= 2 else 'mid'))
        cnt[key][ord(ch) - 97] += 1
pos_info = []
t = 0
for w, L in enumerate(wl):
    for q in range(L):
        key = (min(L, 12), q if q < 3 else (q - L if L - q <= 2 else 'mid'))
        p = cnt[key] / cnt[key].sum()
        pos_info.append(p.tolist()); t += 1
json.dump(pos_info, open(out, 'w'))
P = 36
H = [-(np.array(p) * np.log2(p)).sum() for p in pos_info]
for j in range(P):
    ts = list(range(j, len(y), P))
    hs = sorted((H[t], t, y[t]) for t in ts)
    print(j, 'codes', [y[t] for t in ts], 'best5 H', round(sum(h for h, _, _ in hs[:5]), 1), [(t, round(h, 1)) for h, t, _ in hs[:5]])
