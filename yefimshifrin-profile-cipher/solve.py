#!/usr/bin/env python3
"""u/YefimShifrin profile cipher: reproduce every claim in index.html.

Run:  python3 solve.py            (prints the evidence, writes results.json)

The cipher is a Nihilist cipher whose sums are written as ASCII characters:
    chr( coord(plain letter) + coord(key letter) ),  key ISOLE, period 5,
spaces kept between words.  Coordinates come from a 5x5 Polybius square whose
rows 2-5 are ABDEF / GHIKL / MNOPR / STVWY; row 1 holds the leftover letters
(C, J, Q, U, X, Z minus one), which neither the message nor the key uses.
"""
import json
import os
import random
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
CT = open(os.path.join(HERE, "ciphertext.txt"), encoding="utf-8").read().strip()
WORDS = CT.split()
STREAM = "".join(WORDS)            # the key runs over cipher characters only
PERIOD = 5

ROWS = ["?????", "ABDEF", "GHIKL", "MNOPR", "STVWY"]   # row 1 not recoverable
COORD = {ch: 10 * (r + 1) + (c + 1)
         for r, row in enumerate(ROWS) for c, ch in enumerate(row) if ch != "?"}
LETTER = {v: k for k, v in COORD.items()}
VALID = {10 * r + c for r in range(1, 6) for c in range(1, 6)}

out = {}
print("Ciphertext:", CT)
print(f"{len(WORDS)} words, {len(STREAM)} cipher characters, "
      f"{len(set(STREAM))} distinct, ASCII codes {min(map(ord, STREAM))}-{max(map(ord, STREAM))}")

# ---------------------------------------------------------------- 1. period
print("\n1. Repeated words and their distance in cipher characters")
starts, pos = [], 0
for w in WORDS:
    starts.append(pos)
    pos += len(w)
seen = defaultdict(list)
for i, w in enumerate(WORDS):
    seen[w].append(i)
# multi-word repeats: longest runs of identical consecutive words
reps = []
for n in (2, 1):
    for i in range(len(WORDS) - n + 1):
        for j in range(i + 1, len(WORDS) - n + 1):
            if WORDS[i:i + n] == WORDS[j:j + n] and len("".join(WORDS[i:i + n])) >= 3:
                text = " ".join(WORDS[i:i + n])
                if any(text in r["text"] and r["text"] != text for r in reps):
                    continue
                d = starts[j] - starts[i]
                reps.append({"text": text, "first": starts[i], "second": starts[j], "distance": d})
for r in reps:
    print(f"   {r['text']:10s} at {r['first']:3d} and {r['second']:3d}: distance {r['distance']:3d}"
          f" = 5 x {r['distance'] // 5}" + ("" if r["distance"] % 5 == 0 else "  (NOT a multiple of 5)"))
out["repeats"] = reps

# ------------------------------------------- 2. ciphertext-only Nihilist test
# In a Nihilist cipher each column (fixed key letter, coord K) holds codes
# P + K with P's units digit in 1..5, so the column's codes have units digits
# inside a window of 5 consecutive values (mod 10) and span at most 44.
print("\n2. Ciphertext-only Nihilist signature per key column")
cols = [[ord(ch) for ch in STREAM[k::PERIOD]] for k in range(PERIOD)]


def ok_keys(codes):
    return [K for K in range(11, 56) if K in VALID and all(c - K in VALID for c in codes)]


def window_ok(codes):
    u = {c % 10 for c in codes}
    return any(u <= {(s + t) % 10 for t in range(5)} for s in range(10))


col_info = []
for k, codes in enumerate(cols):
    ks = ok_keys(codes)
    units = sorted({c % 10 for c in codes})
    print(f"   column {k}: {len(codes)} codes, units digits {units}, span {max(codes) - min(codes)},"
          f" key coords that fit: {ks}")
    col_info.append({"column": k, "codes": codes, "units": units, "fit": ks})
out["columns"] = col_info

# null: same column sizes, codes drawn uniformly from the observed range
random.seed(1)
lo, hi = min(map(ord, STREAM)), max(map(ord, STREAM))
trials, hits_all, hits_win = 20000, 0, 0
for _ in range(trials):
    fake = [[random.randint(lo, hi) for _ in col] for col in cols]
    if all(window_ok(c) for c in fake):
        hits_win += 1
    if all(ok_keys(c) for c in fake):
        hits_all += 1
print(f"   null ({trials} random texts, codes uniform {lo}-{hi}): all 5 columns pass the units window"
      f" {hits_win} times, have a fitting key coord {hits_all} times")
out["null"] = {"trials": trials, "window_pass": hits_win, "key_fit": hits_all}

# ------------------------------- 2b. aligning the columns -> simple substitution
# Each column's key coord is known up to the 1-2 choices above.  Subtracting a
# choice from every code gives Polybius coords; the right combination is the
# one where the same plaintext letter gets the same coord in every column, so
# it needs the fewest distinct coords.  (Shifting every column by the same
# row only relabels the square, so fix column 0's choice.)
import itertools
print("\n2b. Column alignments (column 0 fixed at its first choice)")
choices = [c["fit"] for c in col_info]
align = []
for combo in itertools.product(*[[choices[0][0]]] + choices[1:]):
    coords = [ord(ch) - combo[i % PERIOD] for i, ch in enumerate(STREAM)]
    words, p = set(), 0
    for w in WORDS:
        words.add(tuple(coords[p:p + len(w)]))
        p += len(w)
    align.append({"keys": list(combo), "distinct": len(set(coords)), "words": len(words)})
# tie-break: the right alignment also makes repeated plaintext words (I AM,
# written HT and -J) identical, so it has the fewest distinct cipher words
align.sort(key=lambda a: (a["distinct"], a["words"]))
for a in align:
    print(f"   key coords {a['keys']}: {a['distinct']} distinct coordinates, {a['words']} distinct words")
best = align[0]["keys"]
coords = [ord(ch) - best[i % PERIOD] for i, ch in enumerate(STREAM)]
sym = {}
for c in coords:
    sym.setdefault(c, "abcdefghijklmnopqrstuvwxyz"[len(sym)])
pos, pattern = 0, []
for w in WORDS:
    pattern.append("".join(sym[c] for c in coords[pos:pos + len(w)]))
    pos += len(w)
print("   best alignment as a simple substitution (letters = first-appearance labels):")
print("  ", " ".join(pattern))
out["alignments"] = align
out["substitution_view"] = " ".join(pattern)

# ---------------------------------------------------------- 3. key and text
# Each column admits several key coords on its own; the square and the
# plaintext pin them down.  Recover K from the decrypted text, then check.
PT = ("I AM ALL I WAS EVER MEANT TO BE I AM NOTHING KING OF EMPTINESS DOOMED TO BE "
      "A HOLLOW SHELL I AM EMPTY KING OF NOTHINGNESS")
pt_stream = PT.replace(" ", "")
assert [len(w) for w in PT.split()] == [len(w) for w in WORDS]
K = []
for k in range(PERIOD):
    vals = {ord(c) - COORD[p] for c, p in zip(STREAM[k::PERIOD], pt_stream[k::PERIOD])}
    assert len(vals) == 1, (k, vals)
    K.append(vals.pop())
KEY = "".join(LETTER[v] for v in K)
print("\n3. Key coordinates", K, "->", KEY)
out["key"] = {"coords": K, "word": KEY}


def decrypt(ct, key=KEY):
    res, i = [], 0
    for w in ct.split():
        s = ""
        for ch in w:
            s += LETTER.get(ord(ch) - COORD[key[i % len(key)]], "?")
            i += 1
        res.append(s)
    return " ".join(res)


def encrypt(pt, key=KEY):
    res, i = [], 0
    for w in pt.upper().replace("J", "I").split():
        s = ""
        for ch in w:
            if ch.isalpha():
                s += chr(COORD[ch] + COORD[key[i % len(key)]])
                i += 1
        res.append(s)
    return " ".join(res)


dec = decrypt(CT)
print("   decrypt:", dec)
print("   re-encrypt matches ciphertext exactly:", encrypt(dec) == CT)
out["plaintext"] = dec
out["roundtrip"] = encrypt(dec) == CT

# ------------------------------------------------ 4. the 'kind' -> 'king' fix
print("\n4. E9KR: last character R (82) sits in key column", (starts[WORDS.index("E9KR")] + 3) % 5)
k = (starts[WORDS.index("E9KR")] + 3) % 5
print(f"   82 - coord({KEY[k]})={COORD[KEY[k]]} -> {82 - COORD[KEY[k]]} = {LETTER[82 - COORD[KEY[k]]]}"
      f"   (D would be {COORD['D'] + COORD[KEY[k]]} = {chr(COORD['D'] + COORD[KEY[k]])!r})")

# ----------------------------------------------- 5. per-column alphabets
print("\n5. Observed cipher character per plaintext letter and key column")
table = {}
for L in sorted(COORD):
    row = []
    for k in range(PERIOD):
        c = chr(COORD[L] + K[k])
        used = any(p == L for p in pt_stream[k::PERIOD])
        row.append(c if used else "(" + c + ")")   # (x) = letter not used in this column
    table[L] = row
    print(f"   {L} {COORD[L]}: " + "  ".join(f"{x:>4s}" for x in row))
out["unused_letters"] = sorted(set("ABCDEFGHIJKLMNOPQRSTUVWXYZ") - set(pt_stream) - set(KEY))

with open(os.path.join(HERE, "results.json"), "w") as f:
    json.dump(out, f, indent=1)
print("\nwrote results.json")
