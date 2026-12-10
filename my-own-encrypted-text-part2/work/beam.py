"""Blind decode: each cipher byte XOR one of the cyclic-run masks, beam search under lm.py's byte 6-gram.
Cipher bytes shown as space (0x20) may really be NUL (0x00): both are tried."""
import pickle, math, sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
cnt = pickle.load(open(os.path.join(HERE, 'lm.pkl'), 'rb'))
N = len(cnt) - 1
tot1 = sum(cnt[1].values())
cache = {}
def lp(ctx, x):
    key = (ctx, x)
    if key in cache: return cache[key]
    p = (cnt[1].get(bytes([x]), 0) + 0.01) / (tot1 + 2.56)
    for n in range(1, N):
        if len(ctx) < n: break
        c = ctx[-n:]
        den = cnt[n].get(c, 0)
        if den == 0: break
        num = cnt[n + 1].get(c + bytes([x]), 0)
        lam = den / (den + 3.0)
        p = lam * num / den + (1 - lam) * p
    r = math.log(p)
    cache[key] = r
    return r
def rotl(v, s): return ((v << s) | (v >> (8 - s))) & 255
RUNS = sorted({0} | {rotl((1 << L) - 1, s) for L in range(1, 9) for s in range(8)})
def decode(cb, keylp, width=400, nulspace=True):
    beams = [(0.0, b'', [])]
    for i, c in enumerate(cb):
        nb = {}
        cs = [c, 0] if (nulspace and c == 0x20) else [c]
        for sc, txt, ks in beams:
            ctx = txt[-(N - 1):]
            for cc in cs:
                for k, kl in keylp.items():
                    x = cc ^ k
                    s = sc + lp(ctx, x) + kl
                    st = ctx + bytes([x])
                    if st not in nb or nb[st][0] < s:
                        nb[st] = (s, txt + bytes([x]), ks + [k])
        beams = sorted(nb.values(), key=lambda t: -t[0])[:width]
    return beams[0]
if __name__ == '__main__':
    cb = open(os.path.join(HERE, 'ct.bin'), 'rb').read()
    w = json.load(open(os.path.join(HERE, 'mask_weights.json'))) if os.path.exists(os.path.join(HERE, 'mask_weights.json')) else {}
    keylp = {k: math.log(max(w.get('%02x' % k, 0.0), 0.002)) for k in RUNS}
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    sc, txt, ks = decode(cb[lo:hi], keylp, width=int(sys.argv[3]) if len(sys.argv) > 3 else 400)
    print(txt.decode('utf-8', 'replace'))
    print(' '.join('%02x' % k for k in ks))
