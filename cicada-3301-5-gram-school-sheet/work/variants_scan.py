"""Rerun the exhaustive columnar (w<=9) and rail-fence scans on variants:
digits removed (65/67 letters) and the text reversed. Scores + keys only."""
import sys, os, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, score
from transp_scan import col_dec, col_enc_read, railfence_dec
nod = "".join(ch for ch in CT if ch.isalpha())
variants = {"nodig67": nod, "nodig65": nod[:-2], "rev68": CT[:-2][::-1], "rev70": CT[::-1]}
res = []
for tag, text in variants.items():
    for lang in ("en", "es"):
        for r in range(2, 20):
            for off in range(2*(r-1)):
                res.append((score(railfence_dec(text, r, off), lang), lang, tag, f"rail r={r} off={off}"))
        for w in range(2, 10):
            for key in itertools.permutations(range(w)):
                for f, nm in ((col_dec, "coldec"), (col_enc_read, "colenc")):
                    res.append((score(f(text, key), lang), lang, tag, f"{nm} w={w} key={key}"))
res.sort(reverse=True)
for x in res[:20]: print(f"{x[0]:.3f} {x[1]} {x[2]} {x[3]}")
