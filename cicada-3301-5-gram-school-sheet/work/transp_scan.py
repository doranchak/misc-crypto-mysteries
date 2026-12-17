"""Scan classic transpositions of the 70-char (and 68-char, ZZ removed) ciphertext.
Prints best per-quadgram scores and keys only (no raw candidate dumps)."""
import itertools, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, score
def railfence_dec(c, r, off=0):
    n = len(c); cyc = 2*(r-1)
    pat = [((i+off) % cyc) for i in range(n)]
    rail = [p if p < r else cyc-p for p in pat]
    order = sorted(range(n), key=lambda i: (rail[i], i))
    out = [None]*n
    for k, i in enumerate(order): out[i] = c[k]
    return "".join(out)
def col_dec(c, key):
    """Columnar decrypt: key = order in which columns were read (incomplete rows allowed)."""
    w = len(key); n = len(c); rows = -(-n // w); full = n % w or w
    lens = [rows if j < full else rows-1 for j in range(w)]
    cols = [None]*w; p = 0
    for j in key:
        cols[j] = c[p:p+lens[j]]; p += lens[j]
    return "".join(cols[j][i] for i in range(rows) for j in range(w) if i < len(cols[j]))
def col_enc_read(c, key):
    """Inverse direction: treat ciphertext as plaintext written in rows, read columns (tests the other direction)."""
    w = len(key); rows = [c[i:i+w] for i in range(0, len(c), w)]
    return "".join("".join(r[j] for r in rows if j < len(r)) for j in key)
if __name__ == "__main__":
    res = []
    for text, tag in ((CT, "70"), (CT[:-2], "68")):
        for lang in ("en", "es"):
            res.append((score(text, lang), lang, tag, "identity"))
            res.append((score(text[::-1], lang), lang, tag, "reversed"))
            for r in range(2, 25):
                for off in range(2*(r-1)):
                    for rev in (False, True):
                        t = railfence_dec(text[::-1] if rev else text, r, off)
                        res.append((score(t, lang), lang, tag, f"railfence r={r} off={off} rev={rev}"))
            for w in range(2, 10):
                for key in itertools.permutations(range(w)):
                    for f, nm in ((col_dec, "coldec"), (col_enc_read, "colenc")):
                        t = f(text, key)
                        res.append((score(t, lang), lang, tag, f"{nm} w={w} key={key}"))
    res.sort(reverse=True)
    for r in res[:40]:
        print(f"{r[0]:.3f} {r[1]} {r[2]} {r[3]}")
