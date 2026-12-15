"""Recover the safe password of MTC3 'Three Grandchildren, One Safe' from three shares.

Herbert evaluated f(x) = s + a1 x + a2 x^2 + a3 x^3 over the integers (no modulus), so
    y = f(x)  ==>  y mod x = s mod x        (every other term is a multiple of x).
Three tax IDs are pairwise coprime 11-digit numbers, so the Chinese remainder theorem gives
s mod (x1*x2*x3), a 108-bit modulus, while a 13-character ASCII password is < 2^104.
Run from the folder containing this script:  python3 solve.py
"""
import os
import re
from fractions import Fraction
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
SHARES = os.path.join(HERE, "..", "src", "shares.txt")


def read_shares(path):
    txt = open(path, encoding="utf-8").read()
    out = []
    for name, x, y in re.findall(r"(\w+)\s+x = (\d+)\s+y = (\d+)", txt):
        out.append((name, int(x), int(y)))
    return out


def crt(residues):
    s, m = 0, 1
    for r, mi in residues:
        g = gcd(m, mi)
        if (r - s) % g:
            raise ValueError("inconsistent residues")
        l = m // g * mi
        t = ((r - s) // g * pow(m // g, -1, mi // g)) % (mi // g)
        s = (s + m * t) % l
        m = l
    return s, m


def solve_coeffs(points, s):
    """Given s, solve y - s = a1 x + a2 x^2 + a3 x^3 exactly for the three shares."""
    rows = [[Fraction(x), Fraction(x) ** 2, Fraction(x) ** 3, Fraction(y - s)] for x, y in points]
    n = 3
    for c in range(n):
        p = next(i for i in range(c, n) if rows[i][c] != 0)
        rows[c], rows[p] = rows[p], rows[c]
        for i in range(n):
            if i != c:
                f = rows[i][c] / rows[c][c]
                rows[i] = [u - f * v for u, v in zip(rows[i], rows[c])]
    return [rows[i][n] / rows[i][i] for i in range(n)]


def main():
    shares = read_shares(SHARES)
    print("shares read:", [n for n, _, _ in shares])
    for (n1, x1, _), (n2, x2, _) in [(shares[0], shares[1]), (shares[0], shares[2]), (shares[1], shares[2])]:
        print(f"gcd(x_{n1}, x_{n2}) = {gcd(x1, x2)}")
    res = []
    for name, x, y in shares:
        r = y % x
        res.append((r, x))
        print(f"{name:6s} x = {x}  y mod x = {r}  ({x.bit_length()} bits)")
    s, m = crt(res)
    print("CRT modulus M =", m, f"({m.bit_length()} bits);  13 printable chars < 2^104: {2**104 < m}")
    print("s =", s, f"({s.bit_length()} bits)")
    raw = s.to_bytes((s.bit_length() + 7) // 8, "big")
    print("bytes:", raw.hex(" "))
    pw = raw.decode("utf-8")
    print("PASSWORD:", pw, f"(length {len(pw)}, printable ASCII: {all(32 <= b < 127 for b in raw)})")

    # Verification 1: the remaining coefficients are integers in [0, 2^128)
    pts = [(x, y) for _, x, y in shares]
    coeffs = solve_coeffs(pts, s)
    for i, c in enumerate(coeffs, 1):
        ok = c.denominator == 1 and 0 <= c < 2 ** 128
        print(f"a{i} = {c}  integer & 0<=a<2^128: {ok}  ({int(c).bit_length()} bits)")
    a = [int(c) for c in coeffs]
    # Verification 2: re-run Herbert's evaluation and compare with every y
    for name, x, y in shares:
        yy = s + a[0] * x + a[1] * x ** 2 + a[2] * x ** 3
        print(f"re-evaluated f({name}) == y: {yy == y}")
    # Verification 3: uniqueness -- next candidate s + M already exceeds 13 bytes
    print("s + M bits:", (s + m).bit_length(), "> 104:", (s + m).bit_length() > 104)
    # Verification 4: with a 4th share combine() would give the same s (Herbert's own combine)
    import sys
    sys.path.insert(0, os.path.join(HERE, "..", "src"))
    import sharing  # Herbert's file, unchanged
    x4 = 12345678903
    p4 = (x4, s + a[0] * x4 + a[1] * x4 ** 2 + a[2] * x4 ** 3)
    print("Herbert's combine() on 3 real shares + synthetic 4th from recovered f:",
          sharing.number_to_text(sharing.combine(pts + [p4])))


if __name__ == "__main__":
    main()
