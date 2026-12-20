"""(regenerate the language tables before running vigdict/vigsolve/vigrail with QUAD=data/quad_LANG.f32)
build_langquad.py LANG -> data/quad_LANG.f32 from data/LANG_50k.txt word frequencies
(pseudo-text: words sampled by frequency, accents stripped, concatenated)."""
import sys, unicodedata
import numpy as np
lang = sys.argv[1]
ws, cs = [], []
for line in open(f"data/{lang}_50k.txt", encoding="utf-8"):
    p = line.split()
    if len(p) < 2: continue
    w = unicodedata.normalize("NFKD", p[0].upper())
    w = "".join(ch for ch in w if "A" <= ch <= "Z")
    if w: ws.append(w); cs.append(int(p[1]))
cs = np.array(cs, dtype=np.float64); cs /= cs.sum()
rng = np.random.default_rng(1)
idx = rng.choice(len(ws), size=1_500_000, p=cs)
s = "".join(ws[i] for i in idx)
a = np.frombuffer(s.encode(), dtype=np.uint8).astype(np.int64) - 65
c = np.zeros(26 ** 4, dtype=np.float64)
np.add.at(c, ((a[:-3] * 26 + a[1:-2]) * 26 + a[2:-1]) * 26 + a[3:], 1)
lp = np.log((c + 0.5) / (c.sum() + 0.5 * 26 ** 4)).astype(np.float32)
lp.tofile(f"data/quad_{lang}.f32")
print(lang, len(s))
