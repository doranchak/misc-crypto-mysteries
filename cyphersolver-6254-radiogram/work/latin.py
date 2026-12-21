"""German/French scoring for the SWET Latin table (swet1921_latin key.tsv).

Letter trigram model (no spaces, a-z only, umlauts folded) from word-frequency lexicons
of the cyphersolver repository (lang/lexicons/de.json.gz, fr.json.gz; copies in
corpus/latin). Words are concatenated by frequency-weighted sampling of adjacent pairs,
so cross-word trigrams are approximated. Used only to rank Latin-table decodes.
"""
import csv, gzip, json, math, random
from pathlib import Path
import swet

HERE = Path(__file__).resolve().parent
LKEY = {r["pair"]: r["value"] for r in csv.DictReader(
    (HERE.parent / "src/swet1921_latin/key.tsv").read_text(encoding="utf-8").splitlines(),
    delimiter="\t", quoting=csv.QUOTE_NONE)}
FOLD = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "é": "e", "è": "e", "ê": "e", "à": "a",
                      "â": "a", "ç": "c", "î": "i", "ï": "i", "ô": "o", "û": "u", "ù": "u", "ë": "e"})


def build():
    tri = {}
    for lang in ("de", "fr"):
        d = json.load(gzip.open(HERE / "corpus/latin" / f"{lang}.json.gz", "rt", encoding="utf-8"))
        words = [(w.translate(FOLD), c) for w, c in d.items() if w.isalpha()]
        words = [(w, c) for w, c in words if w.isascii()]
        rng = random.Random(1)
        pop = [w for w, _ in words]
        wts = [c for _, c in words]
        text = "".join(rng.choices(pop, weights=wts, k=400000))
        c3, c2 = {}, {}
        for i in range(len(text) - 2):
            c3[text[i:i + 3]] = c3.get(text[i:i + 3], 0) + 1
            c2[text[i:i + 2]] = c2.get(text[i:i + 2], 0) + 1
        tri[lang] = (c3, c2)
    return tri


_T = None


def score(text):
    """Best of German/French mean log P(c | two previous), letters a-z only."""
    global _T
    if _T is None:
        _T = build()
    s = "".join(ch for ch in text.lower() if "a" <= ch <= "z")
    best = None
    for lang, (c3, c2) in _T.items():
        tot = 0.0
        for i in range(2, len(s)):
            tot += math.log((c3.get(s[i - 2:i + 1], 0) + 0.1) / (c2.get(s[i - 2:i], 0) + 2.6))
        v = tot / max(1, len(s) - 2)
        if best is None or v > best[0]:
            best = (v, lang)
    return best


def decode(body, order, fill):
    row = swet.invert(swet.stream(body), order, fill)
    out = []
    for i in range(0, len(row) - 1, 2):
        p = row[i][0] + row[i + 1][0]
        out.append("?" if "?" in p else LKEY.get(p, "?"))
    return "".join(out)
