"""Cipher 60 "Tuesday comes between Wednesday and Friday this week": partial book-cipher analysis.

The ciphertext (src/ct/60.txt) is 53 (word, letter) pairs, split by full stops into
33 + 20 pairs (the second sentence = 13 + 7).  Repeated pairs give the frame away:

    WELL DONE FOR DECIPHERING THIS MESSAGE.  THE PASSWORD IS ??RSI??.

(33 letters, 13 letters, 7 letters; (1,1)(1,2)(1,3) spell THE, (12,1)(12,2)(12,5) give P,A,S;
the last two pairs are the same, so the password ends in a double letter.)

Reading the frame against the pairs gives 33 letter constraints on the first 43 words of
the unknown source text.  The script derives them, checks that the frame is consistent
(no pair gets two different letters), and prints the known letters word by word.

Word patterns that follow from it:
  words 1-3   T H E / ?E?ED / ??E????N   -> "THE VEXED QUESTION" is by far the most common
              fit in Project Gutenberg (615 of ~770 matches of the 3-word pattern).
  words 4-10  O / H / M / WO / A / ?????C / ???L  -> the only phrase in all of Project
              Gutenberg and English Wikipedia (2023) that fits is
              "OF HER (HIS) MAJESTY'S WORKS AND PUBLIC BUILDINGS".
  word 12     PA??S (PARKS?), word 13 ?SP?????G (ESPOUSING? ASPERSING?).

Missing letters of the password: (21,1), (6,2), (32,1).  If word 6 is MAJESTY'S,
(6,2) = A, so the password would be ?ARSI?? with the last two letters the same.  It is not
tested: the source text has not been found.

Usage:
    python3 work/c60_bookcipher.py            # print the constraints
    python3 work/c60_bookcipher.py FILE ...   # also scan plain-text files for windows
                                              # meeting at least 20 of the 33 constraints
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CT = (ROOT / "src" / "ct" / "60.txt").read_text()

sentences = [re.findall(r"\((\d+),(\d+)\)", s) for s in CT.split(".") if "(" in s]
sentences = [[(int(w), int(l)) for w, l in s] for s in sentences]
assert [len(s) for s in sentences] == [33, 20], [len(s) for s in sentences]
sentences = [sentences[0], sentences[1][:13], sentences[1][13:]]  # THE PASSWORD IS | password

FRAME = ["WELLDONEFORDECIPHERINGTHISMESSAGE", "THEPASSWORDIS", None]

cons = {}
for s, txt in zip(sentences, FRAME):
    if txt is None:
        continue
    for pair, ch in zip(s, txt):
        assert cons.get(pair, ch) == ch, (pair, cons[pair], ch)
        cons[pair] = ch

pw = "".join(cons.get(p, "?") for p in sentences[2])

def word_patterns():
    n = max(w for w, _ in cons)
    rows = []
    for w in range(1, n + 1):
        ls = {l: c for (ww, l), c in cons.items() if ww == w}
        if ls:
            rows.append((w, "".join(ls.get(i, "?") for i in range(1, max(ls) + 1))))
    return rows

def scan(path, thr=20):
    text = Path(path).read_text(errors="replace")
    toks = [re.sub(r"[^A-Za-z]", "", t).upper() for t in text.split()]
    toks = [t for t in toks if t]
    items = sorted(cons.items())
    for i in range(len(toks) - 42):
        hit = sum(1 for (w, l), c in items
                  if len(toks[i + w - 1]) >= l and toks[i + w - 1][l - 1] == c)
        if hit >= thr:
            print(f"{path}: {hit}/33 at word {i}: {' '.join(toks[i:i + 45])}")

if __name__ == "__main__":
    print(f"{len(cons)} letter constraints on the first {max(w for w, _ in cons)} words")
    for w, pat in word_patterns():
        print(f"  word {w:2d}: {pat}")
    print("password pairs:", " ".join(f"({w},{l})" for w, l in sentences[2]))
    print("password pattern:", pw, "(last two pairs identical)")
    for f in sys.argv[1:]:
        scan(f)
