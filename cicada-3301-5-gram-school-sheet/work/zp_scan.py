"""Zenit-Polar (Z<->P, E<->O, N<->L, I<->A, T<->R) and Murcielago digit decoding applied first,
then identity / rail fence / exhaustive columnar w<=9, scored with Spanish and English quadgrams."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, score
from transp_scan import col_dec, col_enc_read, railfence_dec
m = {}
for a, b in zip("ZENIT", "POLAR"): m[a] = b; m[b] = a
mu = dict(zip("0123456789", "MURCIELAGO"))
base = CT[:-2]
variants = {"zp": "".join(m.get(c, c) for c in base),
            "zp+murc": "".join(mu.get(m.get(c, c), m.get(c, c)) for c in base),
            "murc": "".join(mu.get(c, c) for c in base)}
res = []
for tag, text in variants.items():
    for lang in ("es", "en"):
        res.append((score(text, lang), lang, tag, "identity"))
        for r in range(2, 20):
            for off in range(2*(r-1)):
                res.append((score(railfence_dec(text, r, off), lang), lang, tag, f"rail r={r} off={off}"))
        for w in range(2, 10):
            for key in itertools.permutations(range(w)):
                for f, nm in ((col_dec, "coldec"), (col_enc_read, "colenc")):
                    res.append((score(f(text, key), lang), lang, tag, f"{nm} w={w} key={key}"))
res.sort(reverse=True)
for x in res[:12]: print(f"{x[0]:.3f} {x[1]} {x[2]} {x[3]}")
