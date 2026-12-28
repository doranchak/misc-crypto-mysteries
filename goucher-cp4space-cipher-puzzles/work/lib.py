"""Shared helpers: quadgram scoring, mono-sub / Vigenere solvers, password oracle.
The quadgram table (26^4 log10 probs, float32) is regenerable with build_quadgrams.py
(Gutenberg books); default path is in the session scratchpad (QUAD env var overrides)."""
import os, random, math, json, subprocess, urllib.parse
import numpy as np
QUAD = os.environ.get('QUAD', '/private/tmp/claude-501/s/773829848773/scratchpad/g/quad_en2.npy')
Q = np.load(QUAD)
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def clean(t): return ''.join(c for c in t.upper() if c in A)
def idx(t): return np.array([ord(c)-65 for c in clean(t)], dtype=np.int64)
def qscore_arr(a):
    if len(a) < 4: return -10.0
    k = ((a[:-3]*26 + a[1:-2])*26 + a[2:-1])*26 + a[3:]
    return float(Q[k].sum())
def qscore(t):
    a = idx(t); return qscore_arr(a)/max(1, len(a)-3)
def ioc(t):
    t = clean(t); n = len(t)
    from collections import Counter
    c = Counter(t); return sum(v*(v-1) for v in c.values())/max(1, n*(n-1))*26

def mono_solve(ct, restarts=20, iters=4000, seed=1):
    """Hill-climb a simple substitution on letters A-Z. returns (score, key, plain) where key[c]=p."""
    rnd = random.Random(seed); a = idx(ct)
    best = (-1e9, None)
    for r in range(restarts):
        key = list(range(26)); rnd.shuffle(key); key = np.array(key)
        s = qscore_arr(key[a]); stale = 0
        while stale < iters:
            i, j = rnd.randrange(26), rnd.randrange(26)
            if i == j: continue
            key[i], key[j] = key[j], key[i]
            s2 = qscore_arr(key[a])
            if s2 > s: s = s2; stale = 0
            else: key[i], key[j] = key[j], key[i]; stale += 1
        if s > best[0]: best = (s, key.copy())
    key = best[1]
    return best[0]/max(1, len(a)-3), ''.join(A[k] for k in key), ''.join(A[k] for k in key[a])

def vig_dec(ct, key, mode='vig', alpha=A):
    out = []; n = len(alpha); k = [alpha.index(c) for c in key]; j = 0
    for c in ct:
        if c not in alpha: out.append(c); continue
        x = alpha.index(c); s = k[j % len(k)]; j += 1
        if mode == 'vig': y = (x - s) % n
        elif mode == 'beau': y = (s - x) % n
        else: y = (x + s) % n  # variant beaufort
        out.append(alpha[y])
    return ''.join(out)

def vig_solve(ct, maxp=20, modes=('vig', 'beau', 'var')):
    """Periodic polyalphabetic with standard alphabet: per-column chi then quadgram polish."""
    t = clean(ct); res = []
    eng = np.array([8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,.15,.77,4.0,2.4,6.7,7.5,1.9,.095,6.0,6.3,9.1,2.8,.98,2.4,.15,2.0,.074])/100
    for mode in modes:
        for p in range(1, maxp+1):
            key = ''
            for c in range(p):
                col = t[c::p]; bestc = None
                for s in range(26):
                    d = vig_dec(col, A[s], mode)
                    f = np.bincount(idx(d), minlength=26)/len(d)
                    chi = ((f-eng)**2/eng).sum()
                    if bestc is None or chi < bestc[0]: bestc = (chi, A[s])
                key += bestc[1]
            pt = vig_dec(t, key, mode)
            res.append((qscore(pt), mode, p, key, pt))
    res.sort(reverse=True); return res[:5]

def oracle(page_id, password):
    """Check a password against a cp4space solvers'-area page via the WordPress REST API.
    Used only with passwords derived from a decryption (no guessing/brute force)."""
    u = f'https://cp4space.hatsya.com/wp-json/wp/v2/pages/{page_id}?_fields=id,title,content&password=' + urllib.parse.quote(password)
    r = subprocess.run(['curl', '-s', '-m', '30', u], capture_output=True, text=True).stdout
    try: d = json.loads(r)
    except Exception: return None, r[:200]
    if 'code' in d: return False, d['code']
    return True, d
