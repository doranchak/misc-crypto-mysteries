#!/usr/bin/env python3
"""Solve u/deathbyandroid's r/codes 18nundj cipher ("A cipher I developed for
the sole purpose of avoiding the methods I often see here", 2023-12-21).

The cipher has three steps:

  1. Letter table (the author's static "hash"): each letter becomes one of 26
     symbols, the bare letters a-t or the bracketed letters (a)-(f).
  2. De-duplication: inside a word, a letter's symbol is appended only if the
     word's cipher string does not already contain it (a substring test).
     Repeated letters vanish, and a bare symbol "x" is also dropped once its
     bracketed twin "(x)" is present: "x" is found inside "(x)".
  3. Repeat pointer (the hash with the posted "{3, 1000}"): if the word's
     cipher string already occurs anywhere in the ciphertext written so far
     (str.find, so it can match inside a longer word), the word is written as
         [ (p + q + 2) ** 3 % 1000 ]
     where p = index in the ciphertext where the bracket is written and
           q = index just past the first earlier occurrence (start + length).

This script

  * checks that the bracket values are cubes mod 1000,
  * resolves every bracket with the context-chosen spans in RESOLVE, after
    checking that each span is one of the ciphertext-only candidates,
  * re-encrypts the decoded words (round trip), and
  * with --verify FILE, re-encrypts your own copy of the source passage and
    compares it token by token with the ciphertext.

The plaintext is a copyrighted passage (the Babel fish entry in Douglas
Adams's "The Hitchhiker's Guide to the Galaxy"), so it is not stored here and
the script prints decoded words only when asked (--decode).

Run:  python3 solve.py [--decode] [--verify passage.txt]
"""
import argparse
import json
import os
import re
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(HERE, "work")

EXP, MOD, K = 3, 1000, 2  # posted as "{3, 1000}"; K = 2 found by fitting

# plain letter -> cipher symbol.  j is inferred: it never occurs in the
# plaintext, and "e" is the only symbol the ciphertext never uses.
P2C = {
    "a": "b", "b": "o", "c": "j", "d": "(a)", "e": "p", "f": "s", "g": "(f)",
    "h": "m", "i": "d", "j": "e", "k": "n", "l": "(c)", "m": "(d)", "n": "(e)",
    "o": "h", "p": "q", "q": "r", "r": "i", "s": "(b)", "t": "c", "u": "f",
    "v": "k", "w": "l", "x": "g", "y": "t", "z": "a",
}
C2P = {v: k for k, v in P2C.items()}
SYM = re.compile(r"\([a-z]\)|[a-z]")
SYMSEQ = re.compile(r"(?:\([a-z]\)|[a-z])+")

# For each bracket, in order: (start, length) of the earlier cipher string it
# points to.  Chosen by reading the decoded text in context; each one is
# checked below against the ciphertext-only candidate list.
RESOLVE = [
    (12, 4), (42, 7), (0, 3), (91, 4), (0, 3), (174, 6), (121, 2), (121, 2),
    (67, 4), (174, 6), (138, 10), (149, 9), (121, 2), (0, 3), (181, 5),
    (193, 5), (5, 1), (0, 3), (278, 13), (343, 4), (0, 3), (174, 6), (0, 3),
    (393, 2), (0, 3), (138, 7), (0, 3), (393, 2), (67, 4), (298, 6), (12,
    4), (5, 1), (4, 6), (11, 6), (91, 4), (664, 3), (317, 2), (664, 3), (91,
    4), (748, 5), (433, 6), (393, 2), (0, 3), (542, 7), (664, 3), (0, 3),
    (138, 10), (425, 7), (577, 4), (582, 5), (124, 5), (370, 6), (700, 4),
    (383, 9), (444, 2), (700, 4), (4, 6), (121, 2), (12, 4), (5, 1), (657,
    3), (748, 11), (242, 4), (444, 2), (657, 3), (1072, 4), (0, 3), (317,
    2), (212, 4), (121, 2), (583, 4), (5, 1), (42, 7), (393, 2), (0, 3),
    (393, 2), (298, 6), (12, 1), (317, 2), (657, 3), (12, 1), (1236, 7),
    (1251, 7), (433, 3), (1216, 4), (42, 7), (1398, 5), (12, 1), (1363, 4),
    (0, 3), (4, 6), (11, 6), (12, 4), (5, 1), (121, 2), (121, 2), (1062, 9),
    (168, 5), (1072, 4), (1077, 9), (444, 2), (1102, 7), (121, 2), (664, 3),
    (1236, 7), (42, 7), (444, 2), (700, 4), (187, 5), (664, 3), (1363, 4),
    (1251, 7), (12, 1), (477, 7), (393, 2), (657, 3), (42, 7), (91, 4), (5,
    1), (393, 2), (657, 3), (1363, 4), (1453, 7), (42, 7), (433, 3), (42,
    4), (1280, 8), (133, 4), (317, 2), (1339, 5), (657, 3), (12, 4), (42,
    7), (133, 4), (0, 3),
]
UNRESOLVED = {66: "extra short word in the author's copy ('have chosen ? to "
                    "see it'): the, it, not, if, any ... all fit the value"}


def units(s):
    return SYM.findall(s)


def plain(e):
    return "".join(C2P[u] for u in units(e))


def encword(word):
    """Steps 1+2: letters -> symbols, appending a symbol only if absent."""
    e = ""
    for ch in word:
        s = P2C[ch]
        if s not in e:
            e += s
    return e


def encrypt(text):
    """Steps 1-3 on whitespace-separated words (non-letters are removed)."""
    out, S = [], ""
    for raw in text.split():
        w = re.sub(r"[^a-z]", "", raw.lower())
        if not w:
            continue
        e = encword(w)
        q0 = S.find(e)
        p = len(S)
        tok = "[%d]" % pow(p + q0 + len(e) + K, EXP, MOD) if q0 >= 0 else e
        out.append(tok)
        S += tok + " "
    return out


ROOTS = {}
for _x in range(MOD):
    ROOTS.setdefault(pow(_x, EXP, MOD), []).append(_x)


def candidates(S, val, maxchars=40):
    """Every earlier cipher string the bracket value can point to."""
    p, out = len(S), []
    for r in ROOTS.get(val, []):
        end = (r - p - K) % MOD
        while end <= p:
            for j in range(end - 1, max(-1, end - maxchars - 1), -1):
                e = S[j:end]
                if " " in e or "[" in e or "]" in e:
                    break
                if SYMSEQ.fullmatch(e) and S.find(e) == j:
                    out.append((j, len(e), r))
            end += MOD
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--decode", action="store_true",
                    help="print the (lossy) decoded words")
    ap.add_argument("--verify", metavar="FILE",
                    help="re-encrypt your copy of the passage and compare")
    a = ap.parse_args()

    raw = open(os.path.join(WORK, "ciphertext.txt")).read().split()
    ct = [t for t in raw if not t.startswith("{") and not t.endswith("}")]
    vals = [int(t[1:-1]) for t in ct if t.startswith("[")]
    words = [t for t in ct if not t.startswith("[")]
    print(f"tokens {len(ct)}: {len(words)} letter words, {len(vals)} brackets "
          f"({len(set(vals))} distinct values)")

    # 1. cube test
    image = set(ROOTS)
    inimg = sum(v in image for v in set(vals))
    even = [v for v in set(vals) if v % 2 == 0]
    five = [v for v in set(vals) if v % 5 == 0]
    print(f"cube residues mod {MOD}: {len(image)} of {MOD}; observed distinct "
          f"values that are cubes: {inimg}/{len(set(vals))} "
          f"(chance {(len(image) / MOD) ** len(set(vals)):.1e})")
    print(f"  even values divisible by 8: {sum(v % 8 == 0 for v in even)}/{len(even)};"
          f" multiples of 5 divisible by 125: {sum(v % 125 == 0 for v in five)}/{len(five)}")
    print("  roots per bracket:", dict(sorted(Counter(len(ROOTS[v]) for v in vals).items())))

    # 2. symbol use
    used = Counter(u for w in words for u in units(w))
    print("symbols used:", len(used), "| never used:",
          sorted(set(C2P) - set(used)))

    # 3. resolve brackets
    S, rows, dec, bi = "", [], [], 0
    ncands = []
    for i, t in enumerate(ct):
        if t.startswith("["):
            v = int(t[1:-1])
            q0, n = RESOLVE[bi]
            cands = candidates(S, v)
            hit = [c for c in cands if c[0] == q0 and c[1] == n]
            assert hit, f"token {i}: chosen span not a candidate"
            e = S[q0:q0 + n]
            whole = (q0 == 0 or S[q0 - 1] == " ") and S[q0 + n] == " "
            rows.append(dict(token=i, value=v, p=len(S), roots=len(ROOTS[v]),
                             root=hit[0][2], q_start=q0, q_end=q0 + n,
                             ref_cipher=e, ref_is_whole_word=whole,
                             candidates=len({(c[0], c[1]) for c in cands}),
                             note=UNRESOLVED.get(bi, "")))
            ncands.append(len({(c[0], c[1]) for c in cands}))
            dec.append(plain(e))
            bi += 1
        else:
            dec.append(plain(t))
        S += t + " "
    print(f"brackets resolved: {bi}/{len(vals)} (all chosen spans are valid "
          f"candidates); unresolved by context: {len(UNRESOLVED)}")
    print(f"  pointer lands on a whole earlier word: "
          f"{sum(r['ref_is_whole_word'] for r in rows)}, inside a longer word: "
          f"{sum(not r['ref_is_whole_word'] for r in rows)}")
    print(f"  ciphertext-only candidates per bracket: 1 for {ncands.count(1)}, "
          f"2-9 for {sum(2 <= c <= 9 for c in ncands)}, 10+ for "
          f"{sum(c >= 10 for c in ncands)}")

    rt = encrypt(" ".join(dec))
    print(f"round trip encrypt(decode(ct)) == ct: {rt == ct}")

    res = dict(source="https://www.reddit.com/r/codes/comments/18nundj/",
               author="u/deathbyandroid", exponent=EXP, modulus=MOD, offset=K,
               key_plain_to_cipher=P2C,
               formula="[ (p + q + 2)^3 mod 1000 ], p = bracket position, "
                       "q = end of first earlier occurrence",
               brackets=rows)

    if a.verify:
        mine = encrypt(open(a.verify, encoding="utf-8").read())
        same = sum(x == y for x, y in zip(mine, ct))
        print(f"--verify: {same}/{len(ct)} tokens identical "
              f"({len(mine)} tokens produced)")
        drops, dups = Counter(), 0
        for rw in open(a.verify, encoding="utf-8").read().split():
            w = re.sub(r"[^a-z]", "", rw.lower())
            e, kept = "", []
            for ch in w:
                if P2C[ch] not in e:
                    e += P2C[ch]
                    kept.append(ch)
                elif ch in kept:
                    dups += 1
                else:
                    drops[ch] += 1
        print(f"  letters lost: {dups} repeats, collisions {dict(drops)}")
        res["verify"] = dict(identical=same, total=len(ct), repeats_lost=dups,
                             collision_losses=dict(drops))

    with open(os.path.join(WORK, "results.json"), "w") as f:
        json.dump(res, f, indent=1)
    print("wrote work/results.json")

    if a.decode:
        print()
        print(" ".join(dec))


if __name__ == "__main__":
    main()
