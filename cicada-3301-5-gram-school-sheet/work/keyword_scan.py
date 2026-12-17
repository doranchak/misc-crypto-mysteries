"""Keyword-derived columnar / Myszkowski orders from words in the post and its context."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, score
from transp_scan import col_dec, col_enc_read
words = ["q6wmgv2zcsrix6t", "onion", "colegio", "hoja", "frustrado", "matcks", "necesitoayuda",
         "ayuda", "otros", "escuela", "tor", "ibera", "iberaaon", "secreto", "clave", "zenitpolar",
         "murcielago", "deepweb", "darkweb", "hidden", "password", "contrasena", "lunes", "school"]
def order(word):
    return sorted(range(len(word)), key=lambda i: (word[i], i))
def mysz(text, word):
    """Myszkowski decrypt: columns with equal key letters are read together row by row."""
    w = len(word); n = len(text); rows = -(-n // w)
    cells = [(r, c) for r in range(rows) for c in range(w) if r*w+c < n]
    seq = []
    for ch in sorted(set(word)):
        cols = [c for c in range(w) if word[c] == ch]
        seq += [(r, c) for r in range(rows) for c in cols if r*w+c < n]
    grid = {}
    for k, cell in enumerate(seq): grid[cell] = text[k]
    return "".join(grid[cell] for cell in cells)
res = []
for text, tag in ((CT, "70"), (CT[:-2], "68")):
    for wd in words:
        k = order(wd.upper()); inv = sorted(range(len(k)), key=lambda i: k[i])
        for kk, nm in ((k, "order"), (inv, "inverse")):
            for f, fn in ((col_dec, "coldec"), (col_enc_read, "colenc")):
                for lang in ("en", "es"):
                    res.append((score(f(text, kk), lang), lang, tag, f"{fn} {nm} {wd}"))
        for lang in ("en", "es"):
            res.append((score(mysz(text, wd.upper()), lang), lang, tag, f"myszkowski {wd}"))
res.sort(reverse=True)
for x in res[:10]: print(f"{x[0]:.3f} {x[1]} {x[2]} {x[3]}")
