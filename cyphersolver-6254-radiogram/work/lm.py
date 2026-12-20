"""Character n-gram LM over the SWET letter alphabet (no spaces).
Corpus: DVP SSSR vols III-IV (pdftotext), the 115 SWET Russian readings of
targets/swet1921 (excluding nothing of 590, which is not among them) and the
stomoniakov1921 Russian Wikipedia sample. Interpolated (Jelinek-Mercer) 1..5-grams."""
import gzip, math, pickle, re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ALPH = "абвгдежзиклмнопрстуфхцчшщыьюя"
FOLD = {"ё": "е", "й": "и", "э": "е", "ъ": "ь"}
N = 5


def norm(s):
    s = s.lower()
    s = "".join(FOLD.get(c, c) for c in s)
    return re.sub(f"[^{ALPH}]+", " ", s)


def corpus_texts(exclude_swet=()):
    c = HERE / "corpus"
    for f in ("dvp_III.txt.gz", "dvp_IV.txt.gz", "ru_wiki_corpus.txt.gz"):
        yield gzip.open(c / f, "rt", encoding="utf-8").read()
    for f in sorted((c / "swet_ru").glob("*.txt")):
        if f.stem in exclude_swet:
            continue
        yield f.read_text(encoding="utf-8")


def build(out=HERE / "lm5.pkl"):
    counts = [Counter() for _ in range(N + 1)]
    for t in corpus_texts():
        for w in norm(t).split():
            # words are joined without spaces in the telegrams: count across word joins
            pass
        s = norm(t).replace(" ", "")
        for n in range(1, N + 1):
            c = counts[n]
            for i in range(len(s) - n + 1):
                c[s[i:i + n]] += 1
    pickle.dump(counts, open(out, "wb"))
    return counts


class LM:
    def __init__(self, path=HERE / "lm5.pkl"):
        if not Path(path).exists():
            build(path)
        self.counts = pickle.load(open(path, "rb"))
        self.tot1 = sum(self.counts[1].values())
        self.lam = [0, 0.02, 0.08, 0.2, 0.35, 0.35]
        self.cache = {}

    def logp(self, ctx, ch):
        key = (ctx[-(N - 1):], ch)
        if key in self.cache:
            return self.cache[key]
        c = self.counts
        p = self.lam[1] * (c[1].get(ch, 0) + 0.5) / (self.tot1 + 15)
        w = self.lam[1]
        for n in range(2, N + 1):
            if len(ctx) >= n - 1:
                h = ctx[len(ctx) - (n - 1):]
                hc = c[n - 1].get(h, 0)
                if hc:
                    p += self.lam[n] * c[n].get(h + ch, 0) / hc
                    w += self.lam[n]
        v = math.log(p / w)
        self.cache[key] = v
        return v

    def score(self, s):
        """Mean log-prob per letter; '?' and non-letters break context."""
        tot, n, ctx = 0.0, 0, ""
        for ch in s:
            if ch not in ALPH:
                ctx = ""
                continue
            tot += self.logp(ctx, ch)
            n += 1
            ctx = (ctx + ch)[-(N - 1):]
        return tot / max(n, 1), n
