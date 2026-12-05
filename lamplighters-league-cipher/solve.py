#!/usr/bin/env python3
"""Lamplighters League loading-screen note: Fibonacci-shift cipher.

Ciphertext (scrap of paper on the desk in the loading-screen art):
    H-
    Ujhwm vn i wcohgaq
    lwjsg zx. Dgtgg oc dqw.
    -K

Key: letter i (counting letters only, spaces/punctuation skipped) is shifted
forward by the i-th term of 1, 2, 3, 5, 8, 13, ... (Fibonacci) mod 26.
Decrypting subtracts the same shifts.

This script
  1. decrypts the note and prints the letter-by-letter table,
  2. runs a key-family search (all generalised-Fibonacci seeds, linear
     progressive keys, Caesar, and a few other number sequences, in both
     directions, with the key running over letters only or over every
     character) and ranks them by English quadgram score,
  3. writes results.json for the report.

Run from the repo root or this folder:
    /opt/homebrew/bin/python3.11 lamplighters-league-cipher/solve.py
"""
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
Q = np.load(os.path.join(HERE, "work", "quad_en.npy"))  # log10 P, index ((a*26+b)*26+c)*26+d

CT_LINES = ["H-", "Ujhwm vn i wcohgaq", "lwjsg zx. Dgtgg oc dqw.", "-K"]
BODY = "Ujhwm vn i wcohgaq lwjsg zx. Dgtgg oc dqw."   # H and K are the plain initials
LETTERS = [c for c in BODY if c.isalpha()]
N = len(LETTERS)


def qscore(s):
    a = np.array([ord(c) - 97 for c in s.lower() if c.isalpha()], dtype=np.int64)
    if len(a) < 4:
        return -99.0
    k = ((a[:-3] * 26 + a[1:-2]) * 26 + a[2:-1]) * 26 + a[3:]
    return float(Q[k].mean())


def fib(n, a=1, b=2):
    out = []
    for _ in range(n):
        out.append(a)
        a, b = b, a + b
    return out


def apply(text, shifts, sign=-1, letters_only=True):
    """sign=-1 decrypts (subtract), +1 encrypts (add)."""
    out, i = [], 0
    for ch in text:
        if ch.isalpha():
            base = 65 if ch.isupper() else 97
            out.append(chr((ord(ch) - base + sign * shifts[i]) % 26 + base))
            i += 1
        else:
            out.append(ch)
            if not letters_only:
                i += 1
    return "".join(out)


def pisano(m):
    a, b, i = 0, 1, 0
    while True:
        a, b, i = b, (a + b) % m, i + 1
        if (a, b) == (0, 1):
            return i


# ---------------------------------------------------------------- 1. decrypt
KEY = fib(N + len(BODY))
PT = apply(BODY, KEY)
rows = []
i = 0
for ch in BODY:
    if ch.isalpha():
        p = apply(ch, [KEY[i]])
        rows.append({"i": i + 1, "c": ch, "fib": KEY[i], "shift": KEY[i] % 26, "p": p})
        i += 1
print(PT)
for r in rows:
    print(f"{r['i']:3d}  {r['c']}  F={r['fib']:>8d}  shift={r['shift']:2d}  -> {r['p']}")

# the crib that gives it away: Ujhwm - There
crib = [(ord(c) - ord(p)) % 26 for c, p in zip("UJHWM", "THERE")]
print("Ujhwm - There =", crib)

# ---------------------------------------------------------------- 2. key-family search
families = []


def add(name, shifts, both=False):
    # For families closed under negation (Fibonacci-type seeds, a+b*i, Caesar),
    # "add with key k" equals "subtract with key -k", so one direction covers both.
    for sign, sdir in (((-1, "subtract"), (+1, "add")) if both else ((-1, "subtract"),)):
        for lo in (True, False):
            pt = apply(BODY, shifts, sign, lo)
            families.append({"family": name, "direction": sdir,
                             "key_runs_over": "letters only" if lo else "every character",
                             "score": round(qscore(pt), 4), "_pt": pt})


L = len(BODY) + 5
for a in range(26):
    for b in range(26):
        add(f"Fibonacci-type seeds ({a}, {b})", [x % 26 for x in fib(L, a, b)])
for a in range(26):
    for b in range(1, 26):
        add(f"Progressive a+b*i (a={a}, b={b})", [(a + b * i) % 26 for i in range(L)])
for a in range(26):
    add(f"Caesar {a}", [a] * L)
primes = [p for p in range(2, 1000) if all(p % d for d in range(2, int(p ** .5) + 1))][:L]
others = {
    "Squares 1,4,9,...": [(i * i) % 26 for i in range(1, L + 1)],
    "Triangular 1,3,6,...": [(i * (i + 1) // 2) % 26 for i in range(1, L + 1)],
    "Primes 2,3,5,7,...": [p % 26 for p in primes],
    "Powers of 2": [pow(2, i, 26) for i in range(L)],
    "Lucas 2,1,3,4,...": [x % 26 for x in fib(L, 2, 1)],
    "Tribonacci 1,1,2,4,...": None,
    "Pell 1,2,5,12,...": None,
}
t = [1, 1, 2]
while len(t) < L:
    t.append(t[-1] + t[-2] + t[-3])
others["Tribonacci 1,1,2,4,..."] = [x % 26 for x in t]
p = [1, 2]
while len(p) < L:
    p.append(2 * p[-1] + p[-2])
others["Pell 1,2,5,12,..."] = [x % 26 for x in p]
for k, v in others.items():
    add(k, v, both=True)

families.sort(key=lambda r: -r["score"])
scores = np.array([r["score"] for r in families])
best = families[0]
rest = scores[1:]
z = (best["score"] - rest.mean()) / rest.std()
print(f"\n{len(families)} keys tried; best = {best['family']} / {best['direction']} / {best['key_runs_over']}"
      f"  score {best['score']:.3f}; next best {families[1]['score']:.3f}; rest mean {rest.mean():.3f} sd {rest.std():.3f}; z = {z:.1f}")
for r in families[:8]:
    print(f"  {r['score']:.3f}  {r['family']:<40s} {r['direction']:<8s} {r['key_runs_over']}")

# English reference: quadgram score of the plaintext vs. typical text
ref = qscore("There is a traitor among us. Trust no one.")
print("plaintext quadgram score", round(ref, 3))

# ---------------------------------------------------------------- 3. save
top = []
for r in families[:12]:
    top.append({k: v for k, v in r.items() if k != "_pt"} | {"is_solution": r is best})
res = {
    "source": "https://www.reddit.com/r/codes/comments/18j6bz2/cipher_in_lamplighters_league_loading_screen/",
    "poster": "u/tpk-aok",
    "ciphertext_lines": CT_LINES,
    "plaintext": PT,
    "plaintext_full": ["H-", PT, "-K"],
    "method": "Each letter (spaces and punctuation skipped) is shifted forward by the next Fibonacci number "
              "1, 2, 3, 5, 8, 13, ... taken mod 26; decrypt by shifting back. Case kept; H and K left as plain initials.",
    "crib_Ujhwm_minus_There": crib,
    "pisano_period_mod_26": pisano(26),
    "letters": rows,
    "key_family_search": {
        "keys_tried": len(families),
        "best": {k: v for k, v in best.items() if k != "_pt"},
        "next_best_score": families[1]["score"],
        "rest_mean": round(float(rest.mean()), 4),
        "rest_sd": round(float(rest.std()), 4),
        "z_best_vs_rest": round(float(z), 1),
        "top": top,
    },
}
with open(os.path.join(HERE, "results.json"), "w") as f:
    json.dump(res, f, indent=1)
print("wrote results.json")
