#!/usr/bin/env python3
"""Things tried before the mod-1365 reading, with summary numbers only
(no raw candidate decryptions are printed).

Usage:  /opt/homebrew/bin/python3.11 -I work/negatives.py src/numbers.txt > results/negatives.txt
"""
import sys, math
import numpy as np

B = 1904628418159341938826
nums = [l.strip() for l in open(sys.argv[1]) if l.strip()]
N = [int(n) for n in nums]
M = [str((n - B) // 3).zfill(22) for n in N]
V = [int(m, 2) for m in M]
hi = [v >> 12 for v in V]
c = [(v - 16 - 1365 * i - 8 * (i % 2)) // 4096 for i, v in enumerate(V)]

print("1. The raw numbers")
g = 0
for n in N:
    g = math.gcd(g, n)
print(f"   gcd of all 24 numbers = {g}; gcd of differences = {math.gcd(*[n - N[0] for n in N[1:]])}")
print("   As bytes/hex (9 bytes each) they are not ASCII; first-10-digit Unix times fall in 2030-2031: no meaning.")
D = '0123456789abcdefghijklmnopqrstuvwxyz'
def tob(n, b):
    s = ''
    while n:
        s = D[n % b] + s; n //= b
    return s
print("   Column structure in other bases (columns with 1 value / 2 values):")
for b in (2, 3, 4, 8, 9, 12, 16, 26, 36):
    rows = [tob(n, b) for n in N]
    L = max(map(len, rows)); rows = [r.rjust(L, '0') for r in rows]
    one = sum(1 for p in range(L) if len({r[p] for r in rows}) == 1)
    two = sum(1 for p in range(L) if len({r[p] for r in rows}) == 2)
    print(f"     base {b:>2}: {L} digits, {one} constant, {two} two-valued")
print("     base 10: 22 digits, 2 constant, 14 two-valued (the rest are two values plus carries)")

def letters_score(vals):
    return sum(1 for x in vals if 65 <= x <= 90 or 97 <= x <= 122 or x == 32)

print("\n2. Reading the high byte (hi = V>>12) or carry-corrected high byte (c) as text")
for name, s in (('hi', hi), ('c', c)):
    best_shift = max(letters_score([(x - k) % 256 for x in s]) for k in range(256))
    best_xor = max(letters_score([x ^ k for x in s]) for k in range(256))
    best_aff = 0
    for a in range(1, 256, 2):
        ai = pow(a, -1, 256)
        for d in range(256):
            best_aff = max(best_aff, letters_score([((x - d) * ai) % 256 for x in s]))
    best_lin = 0
    i = np.arange(24); p = i & 1; arr = np.array(s)
    ok = np.zeros(256, bool); ok[65:91] = ok[97:123] = ok[32] = True
    for A in range(256):
        for Bp in range(256):
            t = (arr - A * i - Bp * p) % 256
            u = (t[None, :] - np.arange(256)[:, None]) % 256
            best_lin = max(best_lin, int(ok[u].sum(1).max()))
    print(f"   {name}: best letters/spaces out of 24 -- Caesar {best_shift}, XOR {best_xor}, affine {best_aff}, "
          f"key A*i + B*(i%2) + D {best_lin}")
print("   The 5 large values (rows 8, 10, 15, 21, 23) never fit with the rest: no reading reaches 24/24.")

print("\n3. Treating the 0/1 digits as one bit stream (rows concatenated, 19-22 bits per row)")
best = 0
for start in (0, 1, 2, 3):
    stream = ''.join(m[start:] for m in M)
    for w in (5, 6, 7, 8):
        for off in range(w):
            vals = [int(stream[j:j + w], 2) for j in range(off, len(stream) - w + 1, w)]
            if w == 5:
                sc = sum(1 for x in vals if 1 <= x <= 26) / len(vals)
            else:
                sc = letters_score(vals) / len(vals)
            best = max(best, sc)
print(f"   best fraction of letters over all 4 x 4 x offsets: {best:.2f} (English text would give ~1.0)")
print("   Bacon-style 5-bit groups inside a row: groups 3-4 are fixed by the row number (see index_tag.txt).")

print("\n4. Linear congruential generator V[i+1] = a*V[i] + b mod 2^k")
for k in range(4, 9):
    mod = 1 << k
    n_sol = sum(1 for a in range(mod) if all((a * V[t] + (V[1] - a * V[0]) - V[t + 1]) % mod == 0 for t in range(23)))
    print(f"   k = {k}: {n_sol} solutions")

print("\n5. Extended Hamming code parity on each 22-bit row (as read, and reversed)")
for rev in (False, True):
    good = 0
    for m in M:
        s = m[::-1] if rev else m
        syn = 0
        for pos, ch in enumerate(s):
            if ch == '1':
                syn ^= pos
        good += (syn == 0 and s.count('1') % 2 == 0)
    print(f"   reversed={rev}: {good} of 24 rows pass")

print("\n6. Multiplicative key V = K*x mod 2^20 with small x: smallest spread of K^-1*V is 11520 (no small x)")

print("\n7. The reading that works: 255 - (V mod 1365), rows bottom to top")
txt = ''.join(chr(255 - v % 1365) for v in V)[::-1]
print(f"   24/24 printable, {letters_score([ord(ch) for ch in txt])} letters/spaces + 1 apostrophe")
