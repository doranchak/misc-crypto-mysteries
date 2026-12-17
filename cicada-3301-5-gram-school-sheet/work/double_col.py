"""Double columnar transposition, exhaustive over all key pairs with widths 2..7
(both columnar directions for each stage), numpy-vectorised. Scores + keys only."""
import sys, os, itertools, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, LP
from transp_scan import col_dec, col_enc_read
lang = sys.argv[1] if len(sys.argv) > 1 else "en"
lp = LP[lang].astype(np.float32)
lp27 = np.zeros((27,)*4, np.float32); lp27[:26, :26, :26, :26] = lp
def perms_for(n):
    P = []; names = []
    probe = [chr(0x100+i) for i in range(n)]
    for w in range(2, 8):
        for key in itertools.permutations(range(w)):
            for f, nm in ((col_dec, "d"), (col_enc_read, "e")):
                out = f(probe, key) if nm == "e" else f("".join(probe), key)
                P.append([ord(c)-0x100 for c in out]); names.append(f"{nm}{w}{key}")
    return np.array(P, np.int16), names
best = []
for text, tag in ((CT, "70"), (CT[:-2], "68")):
    n = len(text)
    codes = np.array([ord(c)-65 if c.isalpha() else 26 for c in text], np.int64)
    P, names = perms_for(n)
    for i1 in range(len(P)):
        idx = P[i1][P]                      # first undo stage-2 key i1? compose: pt = text[P1][P2]
        g = codes[idx]                      # (K, n)
        a, b, c, d = g[:, :-3], g[:, 1:-2], g[:, 2:-1], g[:, 3:]
        valid = (a < 26) & (b < 26) & (c < 26) & (d < 26)
        s = (lp27[a, b, c, d] * valid).sum(1) / valid.sum(1)
        j = int(np.argmax(s))
        best.append((float(s[j]), tag, names[i1], names[j]))
best.sort(reverse=True)
print(lang)
for x in best[:20]: print(f"{x[0]:.3f} {x[1]} stage1={x[2]} stage2={x[3]}")
