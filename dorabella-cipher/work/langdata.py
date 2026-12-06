"""Language corpora for controls + a Latin 5-gram table (interpolated, AZdecrypt-like bytes)."""
import os, re, json, glob, html, unicodedata, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import SCRATCH
LC = os.path.join(SCRATCH, "langcorp")

def letters(s):
    s = unicodedata.normalize("NFKD", s)
    s = "".join(c for c in s if not unicodedata.combining(c))
    s = s.replace("ß", "SS").replace("æ", "AE").replace("œ", "OE").replace("Æ", "AE").replace("Œ", "OE")
    return re.sub(r"[^A-Z ]+", " ", s.upper())

def wiki_text(lang):
    out = []
    for line in open(os.path.join(LC, f"wiki_{lang}.jsonl"), encoding="utf-8"):
        line = line.strip()
        if not line: continue
        try:
            d = json.loads(line)
        except ValueError:
            continue
        for p in d.get("query", {}).get("pages", {}).values():
            t = p.get("extract", "")
            t = re.sub(r"==+[^=]+==+", " ", t)
            out.append(t)
    return letters("\n".join(out))

def latin_files():
    return sorted(glob.glob(os.path.join(LC, "latinlib", "*.html")))

def latin_text(part):
    fs = latin_files(); fs = fs[0::2] if part == "train" else fs[1::2]
    out = []
    for f in fs:
        s = open(f, encoding="utf-8", errors="replace").read()
        s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s, flags=re.S)
        s = html.unescape(re.sub(r"<[^>]+>", " ", s))
        s = re.sub(r"\[\d+\]|\d+", " ", s)
        out.append(s)
    return letters("\n".join(out))

def build_table(text, path):
    a = np.frombuffer(re.sub(r"[^A-Z]", "", text).encode(), dtype=np.uint8).astype(np.int64) - 65
    lam = [0.05, 0.1, 0.15, 0.3, 0.4]
    # conditional probs for orders 1..5 via counts
    def counts(n):
        idx = np.zeros(len(a) - n + 1, dtype=np.int64)
        for k in range(n): idx = idx * 26 + a[k:len(a) - n + 1 + k]
        return np.bincount(idx, minlength=26 ** n).astype(np.float64)
    c = [None] + [counts(n) for n in range(1, 6)]
    p = (c[1] + 0.5) / (c[1].sum() + 13)                      # unigram, add-half
    for n in range(2, 6):
        cn = c[n].reshape(-1, 26); ctx = c[n - 1].reshape(-1, 1)
        ml = np.where(ctx > 0, cn / np.maximum(ctx, 1), 0).reshape(-1)
        prev = np.tile(p.reshape(-1, 26), (26, 1)).reshape(-1) if n > 1 else p
        w = lam[n - 1] / sum(lam[n - 1:]) if False else 0.6
        p = np.where(np.repeat(c[n - 1] > 0, 26), w * ml + (1 - w) * prev, prev)
    lp = np.log(p)
    b = np.clip(np.round(240 + 20 * lp), 0, 255).astype(np.uint8)
    b.tofile(path)
    return b

if __name__ == "__main__":
    tr = latin_text("train")
    print("latin train letters", len(re.sub('[^A-Z]', '', tr)))
    b = build_table(tr, os.path.join(SCRATCH, "lm", "latin.bin"))
    print("latin table mean", b.mean())
    for l in ["fr", "de", "it", "es", "nl"]:
        print(l, len(wiki_text(l)))
    print("latin held-out", len(latin_text("test")))
