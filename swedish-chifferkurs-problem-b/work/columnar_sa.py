"""Columnar transposition SA (both directions), key widths 2..25, Swedish quadgram score."""
import pickle, random, math, sys
from cipher import B
d = pickle.load(open(sys.argv[1], "rb")); Q, qf = d["tables"][4]
CT = sys.argv[2] if len(sys.argv) > 2 else B
N = len(CT)
def sc(p): return sum(Q.get(p[i:i+4], qf) for i in range(len(p)-3))
def dec_cols(key):  # ct = columns read in key order; plaintext rows of width k
    k = len(key); R, extra = divmod(N, k)
    lens = [R + (1 if c < extra else 0) for c in range(k)]
    cols = [None]*k; pos = 0
    for c in key:  # key = order in which columns were read
        cols[c] = CT[pos:pos+lens[c]]; pos += lens[c]
    return "".join(cols[c][r] for r in range(R+1) for c in range(k) if r < lens[c])
def enc_cols(key):  # apply encryption: write ct in rows of width k, read columns in key order
    k = len(key)
    return "".join(CT[c::k] for c in key)
def sa(k, fn, iters=20000):
    key = list(range(k)); random.shuffle(key)
    cur = sc(fn(key)); best = (cur, key[:])
    T = 10.0
    for it in range(iters):
        k2 = key[:]
        r = random.random()
        i, j = sorted(random.sample(range(k), 2))
        if r < 0.5: k2[i], k2[j] = k2[j], k2[i]
        elif r < 0.8:  # move block
            l = random.randint(1, k - 1); s0 = random.randrange(k - l + 1)
            blk = k2[s0:s0+l]; rest = k2[:s0] + k2[s0+l:]; t = random.randrange(len(rest)+1)
            k2 = rest[:t] + blk + rest[t:]
        else: k2[i:j+1] = reversed(k2[i:j+1])
        s = sc(fn(k2))
        if s > cur or random.random() < math.exp((s-cur)/T):
            key, cur = k2, s
            if cur > best[0]: best = (cur, key[:])
        T = max(0.3, T*0.9995)
    return best
out = []
for k in range(2, 26):
    for name, fn in (("dec", dec_cols), ("enc", enc_cols)):
        b = max((sa(k, fn) for _ in range(4 if k > 7 else 1)), key=lambda x: x[0])
        out.append((b[0]/(N-3), k, name, b[1], fn(b[1])))
        print(f"{b[0]/(N-3):.3f} k={k} {name} {fn(b[1])}", flush=True)
print("TOP")
for s, k, name, key, p in sorted(out, reverse=True)[:8]: print(f"{s:.3f} k={k} {name} {key} {p}")
