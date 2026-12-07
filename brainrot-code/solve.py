#!/usr/bin/env python3
"""Brainrot code (r/codes 1ydl43t, u/DevelopmentCreepy181): structure checks,
crib-free key search and decryption.  Writes results.json next to this file.

Run:  python3 brainrot-code/solve.py
Needs only the standard library and a word list (default /usr/share/dict/words).
"""
import itertools
import json
import os
import re
import string
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
CT = open(os.path.join(HERE, "ciphertext.txt")).read().strip()
WORDLIST = sys.argv[1] if len(sys.argv) > 1 else "/usr/share/dict/words"
A = string.ascii_uppercase

# --- 1. tokenize: split before each capital, but keep "NoCap" whole -----------
tokens = re.findall(r"NoCap|[A-Z][a-z]*", CT)
assert "".join(tokens) == CT

# --- 2. NoCap splits the stream into groups ----------------------------------
groups, cur = [], []
for w in tokens:
    if w == "NoCap":
        groups.append(cur)
        cur = []
    else:
        cur.append(w)
groups.append(cur)

first = sorted({w for g in groups for w in g[0::2]})
second = sorted({w for g in groups for w in g[1::2]})
pairs = [[(g[i], g[i + 1]) for i in range(0, len(g), 2)] for g in groups]
pair_counts = Counter(p for g in pairs for p in g)

print(f"{len(tokens)} tokens, {len(set(tokens))} types: {dict(Counter(tokens))}")
print("group lengths (tokens):", [len(g) for g in groups])
print("words at even positions:", first)
print("words at odd positions: ", second)
print("disjoint:", not set(first) & set(second))
print("distinct pairs:", len(pair_counts))

# --- 3. crib-free search: A-Z row-major in a 5x6 grid, rows/cols in any order --
def load_words(path):
    short = {"A", "I", "IS", "IT", "AN", "AS", "AT", "BE", "BY", "DO", "GO", "HE",
             "IN", "ME", "MY", "NO", "OF", "ON", "OR", "SO", "TO", "UP", "US", "WE"}
    out = set()
    for line in open(path):
        w = line.strip().upper()
        if w.isalpha() and (len(w) > 2 or w in short):
            out.add(w)
    return out

words = load_words(WORDLIST)

def word_score(w):
    """Letters in dictionary words; a word also counts if it splits into two."""
    if w in words:
        return len(w)
    for k in range(3, len(w) - 2):
        if w[:k] in words and w[k:] in words:
            return len(w)
    return 0

results, tried = [], 0
for rp in itertools.permutations(first):
    rv = {w: i for i, w in enumerate(rp)}
    for cp in itertools.permutations(second):
        tried += 1
        cv = {w: i for i, w in enumerate(cp)}
        vals = [[6 * rv[a] + cv[b] for a, b in g] for g in pairs]
        if max(max(v) for v in vals) >= 26:
            continue
        out = " ".join("".join(A[x] for x in v) for v in vals)
        results.append((sum(word_score(w) for w in out.split()), out, rp, cp))
results.sort(key=lambda r: -r[0])
max_score = sum(len(g) for g in pairs)
print(f"\norderings tried {tried}, valid (all pairs land on A-Z) {len(results)}")
print("max possible score", max_score)
for r in results[:5]:
    print(f"  {r[0]:2d}  {r[1]}   rows={r[2]} cols={r[3]}")
n_full = sum(1 for r in results if r[0] == max_score)
print("orderings with every word an English word:", n_full)

# --- 4. the key, solved as additive values from the crib ---------------------
best = results[0]
ROW = {w: 6 * i for i, w in enumerate(best[2])}
COL = {w: i for i, w in enumerate(best[3])}
plaintext = best[1]

def decode(ct):
    out = []
    toks = re.findall(r"NoCap|[A-Z][a-z]*", ct)
    i = 0
    while i < len(toks):
        if toks[i] == "NoCap":
            out.append(" ")
            i += 1
            continue
        v = ROW[toks[i]] + COL[toks[i + 1]]
        out.append(A[v] if v < 26 else "?")
        i += 2
    return "".join(out)

def encode(pt):
    inv = {ROW[r] + COL[c]: r + c for r in ROW for c in COL}
    words_ = [w for w in re.sub(r"[^A-Z ]", "", pt.upper()).split()]
    return "NoCap".join("".join(inv[A.index(ch)] for ch in w) for w in words_)

assert decode(CT) == plaintext
assert encode(plaintext) == CT
print("\nplaintext:", plaintext)
print("round trip encode(plaintext) == ciphertext:", encode(plaintext) == CT)

grid = {r: {c: (A[ROW[r] + COL[c]] if ROW[r] + COL[c] < 26 else None) for c in best[3]}
        for r in best[2]}
for r in best[2]:
    print(f"  {r:8s}", " ".join(f"{(grid[r][c] or '·'):>6s}" for c in best[3]))

json.dump({
    "source": "https://www.reddit.com/r/codes/comments/1ydl43t/brainrot_code/",
    "author": "u/DevelopmentCreepy181",
    "ciphertext": CT,
    "tokens": tokens,
    "group_lengths": [len(g) for g in groups],
    "first_words": first,
    "second_words": second,
    "pair_counts": {f"{a} {b}": n for (a, b), n in pair_counts.most_common()},
    "search": {
        "orderings_tried": tried,
        "orderings_valid": len(results),
        "max_score": max_score,
        "orderings_full_score": n_full,
        "top": [{"score": r[0], "decode": r[1], "rows": r[2], "cols": r[3]} for r in results[:10]],
    },
    "key": {
        "space": "NoCap",
        "row_values": ROW,
        "column_values": COL,
        "grid": grid,
        "letter_to_pair": {A[ROW[r] + COL[c]]: f"{r}{c}" for r in ROW for c in COL
                           if ROW[r] + COL[c] < 26},
    },
    "plaintext": plaintext,
}, open(os.path.join(HERE, "results.json"), "w"), indent=1)
print("wrote results.json")
