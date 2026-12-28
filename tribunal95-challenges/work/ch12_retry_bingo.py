"""Challenge 12 first word, retry of 26 December 2026."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
import math, itertools
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; QW = 'QWERTYUIOPASDFGHJKLZXCVBNM'
W = {}
for line in open(os.path.join(HERE, 'data', 'count_1w_top50k.txt')):
    w, c = line.split()
    if w.isalpha() and (len(w) >= 3 or w in ('a','i','an','at','be','by','do','go','he','if','in','is','it','me','my','no','of','on','or','so','to','up','us','we','am','as')):
        W[w.upper()] = math.log10(int(c))
def seg(s):
    n = len(s); best = [0.0] + [-1e9] * n
    for i in range(1, n + 1):
        best[i] = best[i-1] - 4.0
        for j in range(max(0, i - 14), i):
            w = s[j:i]
            if w in W: best[i] = max(best[i], best[j] + W[w] - 8.5)
    return best[n]
maps = {'id': A, 'atb': A[::-1], 'qwenc': QW, 'qwdec': ''.join(A[QW.index(c)] for c in A), 'rot13': A[13:] + A[:13], 'p1': A[1:] + A[:1], 'm1': A[-1:] + A[:-1], 'p2': A[2:] + A[:2], 'm2': A[-2:] + A[:-2]}
def app(m, s): return ''.join(maps[m][A.index(c)] for c in s)
def vig(t, k, op, step=1):
    o = []
    for i, c in enumerate(t):
        x = A.index(c); y = A.index(k[(i * step) % len(k)])
        o.append(A[{'dec': x - y, 'enc': x + y, 'beau': y - x}[op] % 26])
    return ''.join(o)
def autokey(t, k, mode):
    o = []; key = list(k)
    for i, c in enumerate(t):
        p = A[(A.index(c) - A.index(key[i])) % 26]; o.append(p)
        key.append(p if mode == 'p' else c)
    return ''.join(o)
res = []
for t0, tn in (('GYKWFOFERYWK', 'raw'), ('OFRBNINCDFBR', 'w')):
    for rv in (0, 1):
        t1 = t0[::-1] if rv else t0
        for pre in maps:
            t = app(pre, t1)
            for k in [app(km, k0) for k0 in ('BINGO', 'OGNIB', 'ENIGMA', 'AMGINE', 'SECRET') for km in ('id', 'atb', 'qwenc', 'qwdec', 'rot13')]:
                for off in range(len(k)):
                    kk = k[off:] + k[:off]
                    outs = {f'vig-{op}': vig(t, kk, op) for op in ('dec', 'enc', 'beau')}
                    outs['auto-p'] = autokey(t, kk, 'p'); outs['auto-c'] = autokey(t, kk, 'c')
                    for on, o in outs.items():
                        for post in maps:
                            y = app(post, o)
                            for orv in (0, 1):
                                z = y[::-1] if orv else y
                                res.append((seg(z), z, f'{tn} rev={rv} pre={pre} {on} key={kk} post={post} outrev={orv}'))
res.sort(reverse=True)
seen = set(); n = 0
for sc, s, d in res:
    if s in seen: continue
    seen.add(s); n += 1; print(round(sc, 1), s, d)
    if n > 15: break
print(len(res))
