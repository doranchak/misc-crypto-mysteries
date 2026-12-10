"""Do the recovered label strings come from keywords?

Rule tested (the usual one): write a keyword, number its letters 1..9,0 in alphabetical order,
ties left to right.  Also tested: the inverse permutation, and the reversed string; keywords of
exactly 10 letters, and longer words/phrases whose first 10 letters are used.
"""
import sys, os, itertools
ROW, COL = "8231465097", "3819507246"
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")


def kw_digits(w):
    order = sorted(range(10), key=lambda i: (w[i], i))
    d = [0] * 10
    for rank, i in enumerate(order):
        d[i] = (rank + 1) % 10
    return "".join(map(str, d))


def inverse(k):
    inv = [None] * 10
    for i, ch in enumerate(k):
        inv[(int(ch) - 1) % 10] = str((i + 1) % 10)
    return "".join(inv)


targets = {}
for name, k in (("row", ROW), ("col", COL)):
    for form, kk in (("as-is", k), ("inverse", inverse(k)), ("reversed", k[::-1])):
        targets.setdefault(kk, []).append(f"{name} {form}")

words = set()
for fn in ["/usr/share/dict/words", "/usr/share/dict/web2a", "/usr/share/dict/propernames",
           os.path.join(ROOT, "random-email-i-received/work/words_top50k.txt"),
           os.path.join(ROOT, "the-secret-preiss-codes/work/words60k.txt")]:
    try:
        for line in open(fn, encoding="utf-8", errors="ignore"):
            w = "".join(ch for ch in line.split("\t")[0].upper() if ch.isalpha())
            if len(w) >= 10:
                words.add(w)
    except FileNotFoundError:
        pass
# two-word phrases from the top words
top = [l.split()[0].upper() for l in open(os.path.join(ROOT, "random-email-i-received/work/words_top50k.txt"),
                                          encoding="utf-8", errors="ignore") if l.strip()][:8000]
top = [w for w in top if w.isalpha()]
hits = []
for w in words:
    d = kw_digits(w[:10])
    if d in targets:
        hits.append((w, d, targets[d]))
for a, b in itertools.product(top[:3000], top[:3000]):
    w = a + b
    if len(w) >= 10:
        d = kw_digits(w[:10])
        if d in targets:
            hits.append((a + " " + b, d, targets[d]))
print(len(words), "single words tested;", "3000^2 two-word phrases tested")
for h in hits[:60]:
    print(h)
print(len(hits), "hits")
