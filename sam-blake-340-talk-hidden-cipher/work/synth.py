"""Synthetic positive controls for the colossus runs (colossus columnar convention:
plaintext written row-major in K columns, the leftmost len%K columns one taller,
columns read top-to-bottom in key order)."""
import random, sys, os
D = os.path.dirname(os.path.abspath(__file__)) + "/../in"

def col_enc(pt, K, order):
    n = len(pt); return "".join(pt[r*K+c] for c in order for r in range((n - c + K - 1)//K))

def dbl(pt, K1, K2, rng):
    o1 = list(range(K1)); rng.shuffle(o1)
    o2 = list(range(K2)); rng.shuffle(o2)
    return col_enc(col_enc(pt, K1, o1), K2, o2), o1, o2

if __name__ == "__main__":
    out = []
    for name in ("gett", "decl", "zod"):
        pt = open(f"{D}/pt_{name}.txt").read().strip()
        for (K1, K2) in ((9, 11), (10, 12), (11, 13), (12, 14), (13, 17), (16, 19), (20, 23)):
            rng = random.Random(hash((name, K1, K2)) & 0xffff)
            ct, o1, o2 = dbl(pt, K1, K2, rng)
            fn = f"syn_dbl_{name}_{K1}_{K2}"
            open(f"{D}/{fn}.txt", "w").write(ct + "\n")
            out.append(fn)
        # single columnar controls
        for K in (13, 22, 26):
            rng = random.Random(K); o = list(range(K)); rng.shuffle(o)
            open(f"{D}/syn_col_{name}_{K}.txt", "w").write(col_enc(pt, K, o) + "\n")
    print(len(out), "double-columnar synthetics written")
