#!/usr/bin/env python3
"""Reproduce the solution of u/lauren_abrahall's "hash" string (r/codes b8jc4z).

    dldGzHYYJz2hc9Y222lZttXzbJd25G5bYz3zYVXy

Answer: Base64 of "tf3simonsayscoveryourtrackstf3", then a 3-row scytale
(write the 40 Base64 characters in 3 rows of 14, read down the columns).

Run:  python3 work/solve.py      (standard library only; output in solve_output.txt)
"""
import base64
import collections
import itertools
import random
import string

CT = "dldGzHYYJz2hc9Y222lZttXzbJd25G5bYz3zYVXy"
B64 = string.ascii_uppercase + string.ascii_lowercase + string.digits + "+/"


def scytale_encode(text, rows):
    """Write text in `rows` rows (row length = ceil(n/rows)), read down the columns."""
    w = -(-len(text) // rows)
    lines = [text[i:i + w] for i in range(0, len(text), w)]
    return "".join(l[j] for j in range(w) for l in lines if j < len(l))


def scytale_decode(text, rows):
    n = len(text)
    w = -(-n // rows)
    lens = [max(0, min(w, n - r * w)) for r in range(rows)]
    lines = [""] * rows
    i = 0
    for j in range(w):
        for r in range(rows):
            if j < lens[r]:
                lines[r] += text[i]
                i += 1
    return "".join(lines)


def printable(b):
    return all(32 <= x < 127 for x in b)


print("Ciphertext:", CT, f"({len(CT)} chars, {len(set(CT))} distinct)")

# 1. Straight Base64 decoding gives junk (this is what the Reddit thread tried).
raw = base64.b64decode(CT)
print("\n1. Straight Base64 ->", raw)
print("   printable bytes:", sum(32 <= x < 127 for x in raw), "of", len(raw))

# 2. The characters still look like Base64 of plain text.  In Base64 every
#    4-character group holds 3 bytes; for lowercase letters and digits each of
#    the 4 slots can only take certain characters.  Check whether the 40
#    characters could be shared out 10 per slot (Hall's condition).
def slot_sets(c):
    v = B64.index(c)
    first = list(range(0x30, 0x3A)) + list(range(0x61, 0x7B))   # a-z, 0-9
    r = set()
    if any(b >> 2 == v for b in first): r.add(0)
    if any(((b0 & 3) << 4 | b1 >> 4) == v for b0 in first for b1 in first): r.add(1)
    if any(((b1 & 15) << 2 | b2 >> 6) == v for b1 in first for b2 in first): r.add(2)
    if any(b2 & 63 == v for b2 in first): r.add(3)
    return frozenset(r)

SLOTS = {c: slot_sets(c) for c in B64}


def fits(t):
    cnt = collections.Counter(SLOTS[c] for c in t)
    if frozenset() in cnt:
        return False
    n = len(t) // 4
    for k in range(1, 5):
        for S in itertools.combinations(range(4), k):
            if sum(v for ss, v in cnt.items() if ss <= set(S)) > n * k:
                return False
    return True


def fits_in_order(t):
    return all(i % 4 in SLOTS[c] for i, c in enumerate(t))


print("\n2. Could the 40 characters be Base64 of [a-z0-9] text?")
print("   as a multiset:", fits(CT), "  in the given order:", fits_in_order(CT))
bad = [(i, c) for i, c in enumerate(CT) if i % 4 not in SLOTS[c]]
print("   characters sitting in an impossible slot:", len(bad), bad[:8], "...")
random.seed(1)
N = 100000
alnum = B64[:62]
hits = sum(fits("".join(random.choice(alnum) for _ in range(40))) for _ in range(N))
print(f"   random 40-char alphanumeric strings that fit: {hits}/{N}")
print("   -> the characters are a shuffled Base64 encoding of plain text.")

# 3. Crib: the same game used terminal keys wrapped in "tf3 ... tf3"
#    (e.g. "extract tf3persistencetf3").  Base64("tf3") = "dGYz".
crib = base64.b64encode(b"tf3").decode()
print(f"\n3. Crib: Base64('tf3') = {crib}")
for stride in range(1, 14):
    for start in range(len(CT)):
        pos = [start + stride * k for k in range(4)]
        if pos[-1] < len(CT) and "".join(CT[p] for p in pos) == crib:
            print(f"   found at positions {pos} (stride {stride})")

# 4. Stride 3 means three interleaved rows: a scytale.  Try every row count.
print("\n4. Undo a scytale with r rows, then Base64-decode:")
for rows in range(2, 21):
    b64 = scytale_decode(CT, rows)
    try:
        out = base64.b64decode(b64, validate=True)
    except Exception:
        out = None
    if out is not None and printable(out):
        print(f"   rows={rows:2d}  {b64}  ->  {out.decode()}")
    else:
        print(f"   rows={rows:2d}  (not printable)")

# 5. Round trip.
plain = "tf3simonsayscoveryourtrackstf3"
enc = scytale_encode(base64.b64encode(plain.encode()).decode(), 3)
print("\n5. Encode", repr(plain), "-> Base64 -> 3-row scytale =", enc)
print("   matches the posted string:", enc == CT)
