"""Is there anything beyond the first-letter acrostic?  Calibrated check.

For several letter streams taken from the 34 names (2nd letters, last letters, ...)
we score the best of 52 variants (26 Caesar shifts x forward/reversed) with the
AZdecrypt 5-gram table (mean log-score byte per 5-gram) and compare with
  * NULL:  20,000 random 34-letter strings drawn from the letter frequencies of the
           names themselves (same best-of-52 statistic);
  * PLANTED: 2,000 34-letter windows of public-domain English, each given a random
           Caesar shift and a random reversal (same statistic).
The real acrostic (first letters) is included as a sanity check.

Usage: python3 further_layers.py   (needs numpy; 5-gram table from the local AZdecrypt
checkout, path in AZ_5GRAM env var or the default below). Writes ../results/further_layers.txt
"""
import gzip
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
RES = os.path.join(HERE, "..", "results")
AZ = os.environ.get("AZ_5GRAM", os.path.expanduser(
    "~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz"))

G5 = np.frombuffer(gzip.open(AZ).read(), dtype=np.uint8)
assert G5.size == 26 ** 5

# public-domain English for planted controls (Lincoln 1863; US Declaration 1776; Dickens 1859)
PD = """Four score and seven years ago our fathers brought forth on this continent a new nation
conceived in liberty and dedicated to the proposition that all men are created equal Now we are
engaged in a great civil war testing whether that nation or any nation so conceived and so dedicated
can long endure We are met on a great battlefield of that war We have come to dedicate a portion of
that field as a final resting place for those who here gave their lives that that nation might live
When in the course of human events it becomes necessary for one people to dissolve the political
bands which have connected them with another and to assume among the powers of the earth the separate
and equal station to which the laws of nature and of natures God entitle them a decent respect to
the opinions of mankind requires that they should declare the causes which impel them to the
separation It was the best of times it was the worst of times it was the age of wisdom it was the age
of foolishness it was the epoch of belief it was the epoch of incredulity it was the season of Light
it was the season of Darkness it was the spring of hope it was the winter of despair"""
PDL = "".join(c for c in PD.upper() if c.isalpha())

L = 34
rng = np.random.default_rng(20171218)


def best52(X):
    """X: (n, L) ints 0..25 -> best mean 5-gram score over 26 shifts x 2 directions."""
    best = np.full(X.shape[0], -1.0)
    for rev in (False, True):
        Y = X[:, ::-1] if rev else X
        for s in range(26):
            Z = (Y + s) % 26
            idx = (((Z[:, :-4] * 26 + Z[:, 1:-3]) * 26 + Z[:, 2:-2]) * 26 + Z[:, 3:-1]) * 26 + Z[:, 4:]
            best = np.maximum(best, G5[idx].mean(axis=1))
    return best


def arr(s):
    return np.array([ord(c) - 65 for c in s], dtype=np.int64)


def main():
    lay = json.load(open(os.path.join(RES, "layers.json")))
    names = [n["name"].upper() for n in lay["names"]]
    streams = {
        "1st letters (the acrostic)": "".join(n[0] for n in names),
        "2nd letters": "".join(n[1] for n in names),
        "last letters": "".join(n[-1] for n in names),
        "2nd-to-last letters": "".join(n[-2] for n in names),
        "name length as A1Z26": "".join(chr(64 + len(n)) for n in names),
        "diagonal n[i mod len]": "".join(n[i % len(n)] for i, n in enumerate(names)),
        "letter (i mod len) from end": "".join(n[-1 - (i % len(n))] for i, n in enumerate(names)),
    }
    # NULL: letters drawn from the names' own letter distribution
    allc = arr("".join(names))
    freq = np.bincount(allc, minlength=26) / allc.size
    null = best52(rng.choice(26, size=(20000, L), p=freq))
    # PLANTED English, random Caesar + random reversal
    starts = rng.integers(0, len(PDL) - L, size=2000)
    P = np.stack([arr(PDL[s:s + L]) for s in starts])
    P = (P + rng.integers(0, 26, size=(2000, 1))) % 26
    flip = rng.random(2000) < 0.5
    P[flip] = P[flip, ::-1]
    planted = best52(P)
    thr = float(np.quantile(null, 0.999))
    lines = []
    lines.append(f"statistic: best mean 5-gram byte over 26 shifts x 2 directions, length {L}")
    lines.append(f"NULL (20,000 random strings, names' letter freq): mean {null.mean():.1f}  "
                 f"99th pct {np.quantile(null, 0.99):.1f}  99.9th pct {thr:.1f}  max {null.max():.1f}")
    lines.append(f"PLANTED English (2,000 windows, random shift/reversal): mean {planted.mean():.1f}  "
                 f"min {planted.min():.1f}  1st pct {np.quantile(planted, 0.01):.1f}  "
                 f"detected above NULL 99.9th pct: {100 * (planted > thr).mean():.1f}%")
    lines.append("")
    lines.append(f"{'stream':32s} {'letters':36s} {'score':>6s} {'NULL pct':>9s}  verdict")
    for k, s in streams.items():
        sc = float(best52(arr(s)[None, :])[0])
        pct = 100 * (null < sc).mean()
        verdict = "ENGLISH" if sc > thr else "random-like"
        lines.append(f"{k:32s} {s:36s} {sc:6.1f} {pct:8.2f}%  {verdict}")
    txt = "\n".join(lines)
    print(txt)
    open(os.path.join(RES, "further_layers.txt"), "w").write(txt + "\n")


if __name__ == "__main__":
    main()
