"""Calibration for the integer-Shamir attack (MTC3 'Three Grandchildren, One Safe').

(a) planted positives: Herbert's exact split() (integers, 128-bit coefficients, 11-digit x),
    random printable passwords of length 1..13, attack with 3 random shares of 5.
(b) planted negatives: textbook Shamir modulo the prime p = 2^127 - 1, same attack.
(c) the real shares with only TWO of them: how many 12-letter A-Z passwords fit?
(d) German tax-ID plausibility of the three x values (ISO 7064 MOD 11,10 check digit).
Prints only counts/settings. Run from this folder: python3 controls.py
"""
import os
import random
import secrets
import string
import sys
from math import gcd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from solve import crt, read_shares, solve_coeffs  # noqa: E402

PRINTABLE = [c for c in string.printable if 32 <= ord(c) < 127]
LIMIT = 2 ** 104  # 13 bytes


def printable_number(s):
    if s <= 0:
        return False
    b = s.to_bytes((s.bit_length() + 7) // 8, "big")
    return len(b) <= 13 and all(32 <= c < 127 for c in b)


def attack(points):
    """Return every s < 2^104 consistent with the shares: s = y mod x for all, printable,
    and leaving integer coefficients a1..a3 in [0, 2^128)."""
    s0, m = crt([(y % x, x) for x, y in points])
    out = []
    s = s0
    while s < LIMIT:
        if printable_number(s):
            cs = solve_coeffs(points, s)
            if all(c.denominator == 1 and 0 <= c < 2 ** 128 for c in cs):
                out.append(s)
        s += m
    return out


def herbert_split(sv, xs):
    coeffs = [sv] + [secrets.randbits(128) for _ in range(3)]
    return [(x, sum(c * x ** i for i, c in enumerate(coeffs))) for x in xs]


def field_split(sv, xs, p=2 ** 127 - 1):
    coeffs = [sv] + [secrets.randbelow(p) for _ in range(3)]
    return [(x, sum(c * pow(x, i, p) for i, c in enumerate(coeffs)) % p) for x in xs]


def rand_pw(rng):
    return "".join(rng.choice(PRINTABLE) for _ in range(rng.randint(1, 13)))


def rand_xs(rng):
    xs = set()
    while len(xs) < 5:
        xs.add(rng.randint(10 ** 10, 10 ** 11 - 1))
    return list(xs)


def taxid_check(x):
    d = [int(c) for c in str(x)]
    if len(d) != 11 or d[0] == 0:
        return False, "length/leading digit"
    prod = 10
    for v in d[:10]:
        sm = (v + prod) % 10 or 10
        prod = (sm * 2) % 11
    check = 11 - prod
    check = 0 if check == 10 else check
    counts = sorted((d[:10].count(k) for k in set(d[:10])), reverse=True)
    pattern_ok = counts[0] in (2, 3) and counts.count(counts[0]) == 1 and all(c == 1 for c in counts[1:])
    return check == d[10], f"check digit expected {check}, got {d[10]}; first-10 digit pattern ok: {pattern_ok}"


def main():
    rng = random.Random(20261215)
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 1000
    # (a)
    ok = amb = small_m = 0
    for _ in range(n):
        pw = rand_pw(rng)
        sv = int.from_bytes(pw.encode(), "big")
        pts = rng.sample(herbert_split(sv, rand_xs(rng)), 3)
        m = 1
        for x, _ in pts:
            m = m * x // gcd(m, x)
        small_m += m < LIMIT
        found = attack(pts)
        ok += found == [sv]
        amb += len(found) > 1
    print(f"(a) Herbert integer split, {n} planted passwords: exact unique recovery {ok}/{n}, "
          f"ambiguous {amb}, cases with lcm(x) < 2^104 {small_m}")
    # (b)
    hit = anyp = incons = 0
    for _ in range(n):
        pw = rand_pw(rng)
        sv = int.from_bytes(pw.encode(), "big")
        pts = rng.sample(field_split(sv, rand_xs(rng)), 3)
        try:
            s0, m = crt([(y % x, x) for x, y in pts])
        except ValueError:
            incons += 1
            continue
        cands = []
        s = s0
        while s < LIMIT:
            if printable_number(s):
                cands.append(s)
            s += m
        hit += sv in cands
        anyp += bool(cands)
    print(f"(b) proper Shamir mod 2^127-1, {n} planted passwords: true password recovered {hit}/{n}, "
          f"any printable candidate at all {anyp}/{n}, residues mutually inconsistent {incons}/{n}")
    # (c)
    real = read_shares(os.path.join(HERE, "..", "src", "shares.txt"))
    lo = int.from_bytes(b"A" * 12, "big")
    hi = int.from_bytes(b"Z" * 12, "big")
    for i in range(3):
        for j in range(i + 1, 3):
            (n1, x1, y1), (n2, x2, y2) = real[i], real[j]
            s0, m = crt([(y1 % x1, x1), (y2 % x2, x2)])
            k0 = (lo - s0 + m - 1) // m
            s = s0 + k0 * m
            tried = 0
            hits = []
            while s <= hi:
                tried += 1
                b = s.to_bytes(12, "big")
                if all(65 <= c <= 90 for c in b):
                    hits.append(b.decode())
                s += m
            print(f"(c) only {n1}+{n2}: M={m.bit_length()} bits, {tried} candidates in the 12-letter A-Z range, "
                  f"{len(hits)} all-uppercase: {hits}")
    for name, x, y in real:
        print(f"(c) only {name}: s mod x known = {x.bit_length()} bits of a <=104-bit secret")
    # (d)
    for name, x, _ in real:
        good, msg = taxid_check(x)
        print(f"(d) {name} x={x}: valid German tax-ID form: {good} ({msg})")


if __name__ == "__main__":
    main()
