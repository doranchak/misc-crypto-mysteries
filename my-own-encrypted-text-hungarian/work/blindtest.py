"""Blind-decode check with a model the size of the one in index.html: byte n-grams trained on
Toldi prologue + cantos II-XII only (canto I excluded). Usage: python -I blindtest.py 4 64"""
import re, collections, math, sys
import os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'sources') + '/'
def clean(raw):
    body = raw[raw.index('<poem>') + 6: raw.index('</poem>')]
    body = re.sub(r'<ref>.*?</ref>', '', body, flags=re.S).replace("'''", '')
    body = re.sub(r'^:+', '', body, flags=re.M); body = re.sub(r'^ +', '', body, flags=re.M)
    body = re.sub(r'^(\d+)$', r'\1.', body, flags=re.M)
    return body.strip('\n')
train = '\n\n'.join([clean(open(D + 'toldi_00_elohang.wiki').read())] + [clean(open(D + 'toldi_%02d.wiki' % i).read()) for i in range(2, 13)])
train = train.replace('\n', '\r\n').encode('utf-8')
print('train bytes', len(train))
N = int(sys.argv[1])
cnt = [collections.Counter() for _ in range(N + 1)]
for n in range(1, N + 1):
    for i in range(len(train) - n + 1):
        cnt[n][train[i:i + n]] += 1
print('table sizes', [len(c) for c in cnt])
tot1 = sum(cnt[1].values())
cache = {}
def lp(ctx, x):
    key = (ctx, x)
    if key in cache: return cache[key]
    p = (cnt[1].get(bytes([x]), 0) + 0.05) / (tot1 + 12.8)
    for n in range(1, N):
        if len(ctx) < n: break
        c = ctx[-n:]; den = cnt[n].get(c, 0)
        if den == 0: break
        num = cnt[n + 1].get(c + bytes([x]), 0)
        lam = den / (den + 2.0)
        p = lam * num / den + (1 - lam) * p
    r = math.log(p); cache[key] = r; return r
cb = open('../ciphertext.bin', 'rb').read()
truth = open('../plaintext.txt', 'rb').read()
keys = [1 << j for j in range(8)]
W = int(sys.argv[2])
beams = [(0.0, b'')]
for i, c in enumerate(cb):
    nb = {}
    for sc, txt in beams:
        ctx = txt[-(N - 1):]
        for k in keys:
            x = c ^ k
            s = sc + lp(ctx, x)
            st = txt[-(N - 1):] + bytes([x])
            if st not in nb or nb[st][0] < s: nb[st] = (s, txt + bytes([x]))
    beams = sorted(nb.values(), key=lambda t: -t[0])[:W]
out = beams[0][1]
acc = sum(a == b for a, b in zip(out, truth)) / len(truth)
print('byte accuracy', round(acc, 4))
print(out[:700].decode('utf-8', 'replace'))
