"""Running-key beam search: C = P + K (mod 26), both P and K English.
P word boundaries come from the ciphertext's spacing; completed plaintext words
get a dictionary log-frequency bonus. Results are written to files, not printed."""
import numpy as np, re, sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import A, ngram, HERE

WL = os.path.expanduser('~/projects/github/azdecrypt/AZdecrypt/Misc/2-million-wordlist_english_jarlve_reddit.txt')
M64 = (1 << 64) - 1
def h(word):
    x = 0
    for ch in word: x = (x * 31 + ord(ch) - 64) & M64
    return x - (1 << 64) if x >= (1 << 63) else x

def load_dict(topn=300000):
    cache = os.path.join(HERE, f'.dict{topn}.npz')
    if os.path.exists(cache):
        z = np.load(cache); return z['hs'], z['lp']
    hs, lp = [], []
    with open(WL) as f:
        for r, w in enumerate(f):
            if r >= topn: break
            w = w.strip()
            if not w.isalpha(): continue
            hs.append(h(w.upper())); lp.append(-math.log(r + 20))
    hs = np.array(hs, dtype=np.int64); lp = np.array(lp)
    o = np.argsort(hs, kind='stable'); hs, lp = hs[o], lp[o]
    # keep first (best) of duplicates
    keep = np.ones(len(hs), bool); keep[1:] = hs[1:] != hs[:-1]
    np.savez(cache, hs=hs[keep], lp=lp[keep]); return hs[keep], lp[keep]

def tokenize(text):
    """letters-only stream + set of indices where a plaintext word ends"""
    s, ends = [], set()
    for tok in re.findall(r'[A-Za-z]+', text):
        s.extend(tok.upper()); ends.add(len(s) - 1)
    return ''.join(s), ends

def solve(cipher, ends, B=20000, alpha=6.0, unk=-16.0, fixed=None, kw=1.0, pw=1.0, dedup=True):
    g5 = ngram(5).astype(np.float32); g4 = ngram(4).astype(np.float32)
    hs, lp = load_dict()
    c = np.array([A.index(x) for x in cipher])
    N = len(c); fixed = fixed or {}
    # init: all 26^4 plaintext prefixes
    idx = np.arange(26 ** 4)
    P = np.stack([(idx // 26 ** (3 - j)) % 26 for j in range(4)], 1)
    for j in range(4):
        if j in fixed: pass
    K = (c[:4][None, :] - P) % 26
    sc = pw * g4[idx] + kw * g4[(K * (26 ** np.arange(3, -1, -1))).sum(1)]
    ok = np.ones(len(idx), bool)
    for j in range(4):
        if j in fixed: ok &= P[:, j] == fixed[j]
    P, K, sc = P[ok], K[ok], sc[ok]
    # word hash state
    wh = np.zeros(len(P), np.int64); 
    with np.errstate(over='ignore'):
        for j in range(4):
            wh = wh * 31 + (P[:, j] + 1)
            if j in ends:
                pos = np.searchsorted(hs, wh); pos = np.minimum(pos, len(hs) - 1)
                hit = hs[pos] == wh
                sc = sc + alpha * np.where(hit, lp[pos], unk); wh = np.zeros_like(wh)
    o = np.argsort(-sc)[:B]
    P, K, sc, wh = P[o], K[o], sc[o], wh[o]
    hist_parent, hist_p = [None] * N, [None] * N
    full_p = [P[:, j].copy() for j in range(4)]  # only for first 4 steps traceback
    first4 = P.copy()
    parent_rows = []
    letters = []
    for i in range(4, N):
        nb = len(sc)
        p = np.arange(26)[None, :].repeat(nb, 0)  # (nb,26)
        if i in fixed:
            p = np.full((nb, 1), fixed[i])
        k = (c[i] - p) % 26
        pi = (P * np.array([26**4, 26**3, 26**2, 26])).sum(1)[:, None] + p
        ki = (K * np.array([26**4, 26**3, 26**2, 26])).sum(1)[:, None] + k
        s = sc[:, None] + pw * g5[pi] + kw * g5[ki]
        with np.errstate(over='ignore'):
            nwh = wh[:, None] * 31 + (p + 1)
        if i in ends:
            pos = np.searchsorted(hs, nwh.ravel()); pos = np.minimum(pos, len(hs) - 1)
            hit = (hs[pos] == nwh.ravel()).reshape(nwh.shape)
            s = s + alpha * np.where(hit, lp[pos].reshape(nwh.shape), unk)
            nwh = np.zeros_like(nwh)
        flat = s.ravel()
        if flat.size > B:
            o = np.argpartition(-flat, min(flat.size - 1, 3 * B))[:3 * B]
        else:
            o = np.arange(flat.size)
        par, col = np.divmod(o, s.shape[1])
        if dedup:
            W4 = np.array([26**3, 26**2, 26, 1])
            sp = (P[par, 1:] * W4[1:] * 26).sum(1) // 26 * 26 + p[par, col]
            sk = (K[par, 1:] * W4[1:] * 26).sum(1) // 26 * 26 + k[par, col]
            sid = sp.astype(np.int64) * 26**4 + sk
            oo = np.argsort(-flat[o], kind='stable')
            _, first = np.unique(sid[oo], return_index=True)
            keep = oo[first]
            keep = keep[np.argsort(-flat[o][keep])][:B]
            o, par, col = o[keep], par[keep], col[keep]
        else:
            o, par, col = o[:B], par[:B], col[:B]
        newp = p[par, col]; newk = k[par, col]
        P = np.concatenate([P[par, 1:], newp[:, None]], 1)
        K = np.concatenate([K[par, 1:], newk[:, None]], 1)
        sc = flat[o]; wh = nwh[par, col]
        parent_rows.append(par); letters.append(newp)
    best = int(np.argmax(sc))
    out = []
    r = best
    for i in range(len(letters) - 1, -1, -1):
        out.append(letters[i][r]); r = parent_rows[i][r]
    out = list(first4[r]) + out[::-1]
    pt = ''.join(A[x] for x in out)
    kt = ''.join(A[(c[i] - out[i]) % 26] for i in range(N))
    return pt, kt, float(sc[best])
