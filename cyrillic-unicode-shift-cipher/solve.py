#!/usr/bin/env python3
"""Solve u/Away-Choice-8630's two "friend" ciphers (r/Cipher, 28 Jul 2026).

1. лёњЈмёѕЈЪэњіэњћЕдээ  -> subtract 1000 from every Unicode code point
2. 25/8/11/17/26/ /26/23/10/25/1/14 -> A1Z26 numbers, then Caesar +4

Run:  python3 solve.py
"""
import string

C1 = "лёњЈмёѕЈЪэњіэњћЕдээ"
C2 = "25/8/11/17/26/ /26/23/10/25/1/14"

# English check: share of characters that are letters or spaces, plus how
# many of the produced words are in the system dictionary (/usr/share/dict/words,
# which does not contain the answers as phrases, so the test is not circular).
try:
    WORDS = {w.strip().lower() for w in open("/usr/share/dict/words") if len(w.strip()) >= 3}
except OSError:
    WORDS = set()


def shift_codepoints(s, k):
    return "".join(chr(ord(c) - k) for c in s)


# --- cipher 1: Unicode code-point shift -----------------------------------
cps = [ord(c) for c in C1]
print("Cipher 1 code points:", " ".join(f"U+{c:04X}" for c in cps))
lo, hi = min(cps), max(cps)
# every offset that lands *all* characters in printable ASCII 32..126
offsets = [k for k in range(hi - 126, lo - 32 + 1)]
print(f"Offsets that keep every character printable ASCII: {offsets[0]}..{offsets[-1]}")
best = None
for k in offsets:
    t = shift_codepoints(C1, k)
    letters = sum(ch.isalpha() or ch == " " for ch in t) / len(t)
    hits = sum(w.strip("-").lower() in WORDS for w in t.replace("-", " ").split())
    print(f"  offset {k:4d}: letters+spaces {letters:4.0%}  dictionary words {hits}")
    if best is None or (hits, letters) > best[0]:
        best = ((hits, letters), k, t)
_, k1, p1 = best
print(f"Best offset {k1}: {p1!r}")
assert k1 == 1000 and p1 == "Sir Tim Berners-Lee"
# round trip
assert "".join(chr(ord(c) + 1000) for c in p1) == C1
print("Round trip (+1000) reproduces the ciphertext: True\n")

# --- cipher 2: A1Z26 + Caesar ---------------------------------------------
tokens = C2.split("/")
nums = [None if t.strip() == "" else int(t) for t in tokens]
nums = [n for i, n in enumerate(nums) if not (n is None and tokens[i] == "")]
U = string.ascii_uppercase


def a1z26_shift(nums, s):
    return "".join(" " if n is None else U[(n - 1 + s) % 26] for n in nums)


print("Cipher 2 numbers:", nums)
best = None
for s in range(26):
    t = a1z26_shift(nums, s)
    hits = sum(w.lower() in WORDS for w in t.split())
    if best is None or hits > best[0]:
        best = (hits, s, t)
    print(f"  shift +{s:2d}: dictionary words {hits}")
_, s2, p2 = best
print(f"Best shift +{s2}: {p2!r}")
assert s2 == 4 and p2 == "CLOUD DANCER"
# encoding direction: letter -> shift back 4 -> A1Z26
enc = "/".join(" " if ch == " " else str((U.index(ch) - 4) % 26 + 1) for ch in p2)
print("Re-encoded:", enc)
assert enc == C2
print("Round trip reproduces the numbers exactly: True")
