#!/usr/bin/env python3
"""Step 2-3: the 20-bit values V carry a row tag in their low 12 bits, and the
character sits in V mod 1365.

Usage:  python3 -I work/index_tag.py src/numbers.txt > results/index_tag.txt
"""
import sys
from collections import Counter

B = 1904628418159341938826
nums = [l.strip() for l in open(sys.argv[1]) if l.strip()]
V = [int(str((int(n) - B) // 3), 2) for n in nums]

print("V = binary value of (N - B)/3\n")
print(" i   V       hex     hi=V>>12  lo=V&0xFFF  16+1365i+8(i%2) mod 4096")
for i, v in enumerate(V):
    pred = (16 + 1365 * i + 8 * (i % 2)) % 4096
    print(f"{i:>2}  {v:>6}  {v:05X}   {v>>12:>6}    {v&0xFFF:>6}      {pred:>6}  {'ok' if pred == v & 0xFFF else 'NO'}")
print("\nThe low 12 bits depend only on the row number i: they hold no message.")
print("Low 4 bits = 13*i mod 16, so the last decimal digit of N has period 2,")
print("the last two digits period 4, the last three period 8, the last four period 16.")

cands = {
    'hi = V >> 12': [v >> 12 for v in V],
    'hi minus carry, (V - 16 - 1365 i - 8(i%2)) / 4096': [(v - 16 - 1365 * i - 8 * (i % 2)) // 4096 for i, v in enumerate(V)],
    'V mod 1365': [v % 1365 for v in V],
}
print("\nCandidate payloads (24 values each) and how many distinct values they have:")
for k, arr in cands.items():
    cnt = Counter(arr)
    print(f"  {k:<55} distinct {len(cnt):>2}  most common {cnt.most_common(3)}")

s = cands['V mod 1365']
print("\nWhy mod 1365: 4096 = 3*1365 + 1, so V = 4096*hi + lo gives V mod 1365 = (hi + lo) mod 1365.")
print("V mod 1365 has a value that occurs 4 times (223) and 255 - 223 = 32 = space.")
print("255 - (V mod 1365), top to bottom :", repr(''.join(chr(255 - x) for x in s)))
print("same, bottom to top               :", repr(''.join(chr(255 - x) for x in s)[::-1]))

print("\nWith s = V mod 1365 known, the rest of V is a multiple of 1365:")
print(" i   s    (4096*s - V)/1365 = r_i   48 + 24*(i%2) - i")
for i, (v, x) in enumerate(zip(V, s)):
    r = (4096 * x - v) // 1365
    assert (4096 * x - v) % 1365 == 0
    print(f"{i:>2}  {x:>3}   {r:>4}                        {48 + 24*(i%2) - i:>4}")
print("\nSo V_i = 4096*(255 - c_i) - 1365*r_i exactly, with r_i = 48 - i (even rows) or 72 - i (odd rows).")
print("Equivalently, the 20-bit complement W = 2^20 - 1 - V = 4096*c + 1365*(r + 3), so W mod 1365 = c directly.")
