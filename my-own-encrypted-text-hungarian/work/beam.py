"""Blind decode: each ciphertext byte -> 8 one-bit-flip candidates, beam search under a Hungarian
byte 5-gram (lm.py). This is how the plaintext was first read (output in beam_full.txt).
Usage: python -I beam.py 0 5206"""
import pickle, math, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
cnt = pickle.load(open(os.path.join(HERE, 'lm5.pkl'), 'rb'))
N = 5
tot1 = sum(cnt[1].values())
cache = {}
def lp(ctx, x):
    key = (ctx, x)
    if key in cache: return cache[key]
    # interpolated absolute-ish backoff (simple)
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
def decode(cb, keys, keylp, width=300):
    beams = [(0.0, b'', [])]
    for i, c in enumerate(cb):
        nb = {}
        for sc, txt, ks in beams:
            ctx = txt[-(N - 1):]
            for k in keys:
                x = c ^ k
                s = sc + lp(ctx, x) + keylp[k]
                st = txt[-(N - 1):] + bytes([x])
                if st not in nb or nb[st][0] < s:
                    nb[st] = (s, txt + bytes([x]), ks + [k])
        beams = sorted(nb.values(), key=lambda t: -t[0])[:width]
    return beams[0]
if __name__ == '__main__':
    cb = open(os.path.join(HERE, '..', 'ciphertext.bin'), 'rb').read()
    keys = [1 << j for j in range(8)]
    keylp = {k: math.log(1 / 8) for k in keys}
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    sc, txt, ks = decode(cb[lo:hi], keys, keylp)
    print(txt.decode('utf-8', 'replace'))
    print(' '.join('%x' % (k.bit_length()) for k in ks))
