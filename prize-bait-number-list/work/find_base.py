#!/usr/bin/env python3
"""Step 1: show that every number is  B + 3 * (a 22-digit string of 0s and 1s).

Usage:  python3 -I work/find_base.py src/numbers.txt > results/base_search.txt

* Prints, for each of the 22 digit columns, the digits that occur.  Each column
  holds only two digits that differ by 3 (mod 10), plus a third/fourth value
  where a carry comes in from the column to its right.
* Then searches, right to left with carries, for every constant B such that
  (N - B) / 3 has only digits 0 and 1 for all 24 numbers.  Exactly two exist;
  they differ only in the second digit (19... or 16...), i.e. in whether the
  binary strings have a leading 1 at position 2^20 or not.
"""
import sys

nums = [l.strip() for l in open(sys.argv[1]) if l.strip()]
L = len(nums[0])
assert all(len(n) == L for n in nums)

print(f"{len(nums)} numbers, all {L} digits long\n")
print("column  digits (row 1..24)          distinct  mod-3 classes")
for p in range(L):
    col = ''.join(n[p] for n in nums)
    ds = sorted(set(col))
    print(f"{p:>5}   {col}   {''.join(ds):<8}  {sorted(set(int(c) % 3 for c in col))}")

rev = [[int(c) for c in n[::-1]] for n in nums]
sols = []


def dfs(k, carries, bdig, mdig):
    if k == L:
        if all(c == 0 for c in carries):
            sols.append((bdig[:], [m[:] for m in mdig]))
        return
    for b in range(10):
        newc, ms = [], []
        for i, r in enumerate(rev):
            hit = None
            for m in (0, 1):
                v = b + 3 * m + carries[i]
                if v % 10 == r[k]:
                    hit = (m, v // 10)
                    break
            if hit is None:
                break
            ms.append(hit[0]); newc.append(hit[1])
        else:
            bdig.append(b)
            for i in range(len(rev)):
                mdig[i].append(ms[i])
            dfs(k + 1, newc, bdig, mdig)
            bdig.pop()
            for i in range(len(rev)):
                mdig[i].pop()


dfs(0, [0] * len(rev), [], [[] for _ in rev])
print(f"\nconstants B with (N - B)/3 made only of digits 0/1: {len(sols)}")
for b, ms in sols:
    B = ''.join(map(str, b[::-1]))
    print(f"\nB = {B}   (B/3 = {int(B)//3}, B mod 3 = {int(B)%3})")
    for n, m in zip(nums, ms):
        mm = ''.join(map(str, m[::-1]))
        assert int(n) == int(B) + 3 * int(mm)
        print(f"  {n} = B + 3 x {mm}")
