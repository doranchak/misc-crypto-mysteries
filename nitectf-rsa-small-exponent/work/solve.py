#!/usr/bin/env python3
"""Solve r/codes zu41vf (niteCTF 2022 'itsybitsyrsa'): c is an exact 19th power.

Only the ciphertext was posted.  Textbook RSA with e = 19 and a modulus far
larger than m**19 never reduces, so c = m**19 over the integers and the
integer 19th root gives m.  This script finds e from c alone by testing every
exponent 2..2000 for an exact integer root, then decodes the root as bytes.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
c = int(open(os.path.join(HERE, "..", "src", "ciphertext.txt")).read().strip())


def iroot(x, n):
    """Floor of the n-th root of x (x >= 0), by binary search on bit length."""
    lo, hi = 0, 1 << ((x.bit_length() + n - 1) // n + 1)
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if mid ** n <= x:
            lo = mid
        else:
            hi = mid - 1
    return lo


print(f"c: {len(str(c))} decimal digits, {c.bit_length()} bits")
exact = []
for e in range(2, 2001):
    r = iroot(c, e)
    if r ** e == c:
        exact.append((e, r))
print("exponents with an exact integer root (2..2000):", [e for e, _ in exact])

e, m = exact[0]
b = m.to_bytes((m.bit_length() + 7) // 8, "big")
print(f"e = {e}; m has {m.bit_length()} bits, {len(b)} bytes")
print("m =", m)
print("bytes:", b)
print("flag:", b.decode("ascii"))

# cross-check with the factorisation reported by factordb (status FF)
p1, p2 = 3, 10667
p3 = 102275430446584247365635083145310874377586599515947050964499325446596233223293
assert m == p1 * p2 * p3
assert c == (p1 ** 19) * (p2 ** 19) * (p3 ** 19)
print("factordb check: c = 3^19 * 10667^19 * p78^19  -> OK")
