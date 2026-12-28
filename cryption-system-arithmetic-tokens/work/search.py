"""Is si=1, pt=5, hx=6, dq=8 with ':'=+, '|'=x, '~'=- the only reading?

Search every value 0..30 for each token and every meaning of the three
operators from {+, -, x, concat}, evaluate the 20 distinct letter
expressions, keep settings where all 20 values are distinct and fall in
1..26 (A1Z26) or 0..25 (A0Z25), then score the plaintext by how many words
are in the system dictionary.  Prints counts and keys only.
"""
import itertools, json, sys, pathlib
import numpy as np
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from cipher import split_words, split_letters, tokenize

ct = pathlib.Path(sys.argv[1]).read_text().strip()
words = [split_letters(w) for w, _ in split_words(ct)]
exprs = sorted({e for w in words for e in w})
print("letters:", sum(len(w) for w in words), "words:", len(words), "distinct expressions:", len(exprs))

R = 31
grid = np.stack(np.meshgrid(*[np.arange(R)] * 4, indexing="ij"), -1).reshape(-1, 4)
vals = {t: grid[:, i].astype(np.int64) for i, t in enumerate(["si", "pt", "hx", "dq"])}

def cat(a, b):
    digits = np.where(b >= 10, 100, 10)
    return a * digits + b
OPS = {"+": np.add, "-": np.subtract, "x": np.multiply, "cat": cat}

def ev(expr, add, mul, sub):
    toks = tokenize(expr); pos = 0
    def atom():
        nonlocal pos
        t = toks[pos]; pos += 1
        if t == "(":
            v = s(); pos += 1; return v
        return vals[t]
    def p():
        nonlocal pos
        v = atom()
        while pos < len(toks) and toks[pos] == "|":
            pos += 1; v = mul(v, atom())
        return v
    def s():
        nonlocal pos
        v = p()
        while pos < len(toks) and toks[pos] in ":~":
            op = toks[pos]; pos += 1
            v = add(v, p()) if op == ":" else sub(v, p())
        return v
    return s()

dictwords = {w.strip().upper() for w in open("/usr/share/dict/words") if w.strip().isalpha()}
results = []
for (na, a), (nm, m), (ns, s_) in itertools.product(OPS.items(), repeat=3):
    V = np.stack([ev(e, a, m, s_) for e in exprs], 1)        # (combos, 20)
    srt = np.sort(V, 1)
    distinct = (np.diff(srt, axis=1) != 0).all(1)
    for base, lo, hi in (("A1Z26", 1, 26), ("A0Z25", 0, 25)):
        ok = distinct & (V.min(1) >= lo) & (V.max(1) <= hi)
        for idx in np.nonzero(ok)[0]:
            mp = {e: chr(65 + int(v) - lo) for e, v in zip(exprs, V[idx])}
            plain = [ "".join(mp[e] for e in w) for w in words]
            hits = sum(w in dictwords for w in plain)
            results.append((hits, base, ":=" + na, "|=" + nm, "~=" + ns,
                            dict(zip(["si", "pt", "hx", "dq"], map(int, grid[idx])))))
results.sort(key=lambda r: -r[0])
print("settings with 20 distinct in-range letters:", len(results))
from collections import Counter
print("dictionary-word hits distribution (of 14 words):", sorted(Counter(r[0] for r in results).items(), reverse=True)[:8])
for r in results[:6]:
    print(r)
out = pathlib.Path(sys.argv[2])
out.write_text(json.dumps({"n_settings": len(results),
    "hit_distribution": sorted(Counter(r[0] for r in results).items(), reverse=True),
    "top": [list(r) for r in results[:20]]}, indent=1))
