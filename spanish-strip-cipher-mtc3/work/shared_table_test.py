# Does Part 3 reuse the homophone table of Part 1, Part 2 or Figure 1 (with a different strip position)?
# If so, Part 3 numbers mapped to that table's groups form a monoalphabetic text -> IC near Spanish (~0.07).
import sys, random
sys.path.insert(0, ".")
from keys_parts12 import CYCLES1, GROUPS2
from ssc_machine import FIG1
ct = [int(x) for x in open("../src/ct3.txt").read().split()]
def groups(d):
    m = {}
    for k, v in d.items():
        nums = v.split() if isinstance(v, str) else v
        for n in nums: m[int(n)] = k
    return m
def ic(seq):
    from collections import Counter
    c = Counter(seq); n = len(seq)
    return sum(v*(v-1) for v in c.values()) / (n*(n-1)) if n > 1 else 0
for name, d in [("Part1", CYCLES1), ("Part2", GROUPS2), ("Fig1", FIG1)]:
    m = groups(d)
    lab = [m[x] for x in ct if x in m]
    cover = len(lab) / len(ct)
    # null: random partition with the same group sizes over the same covered numbers
    sizes = {}
    for k in m.values(): sizes[k] = sizes.get(k, 0) + 1
    nulls = []
    for t in range(2000):
        nums = list(m.keys()); random.shuffle(nums)
        mm, i = {}, 0
        for k, s in sizes.items():
            for n in nums[i:i+s]: mm[n] = k
            i += s
        nulls.append(ic([mm[x] for x in ct if x in mm]))
    nulls.sort()
    p = sum(1 for v in nulls if v >= ic(lab)) / len(nulls)
    print("%s: coverage %.2f  IC %.4f  null median %.4f  p(null>=obs) %.3f" % (name, cover, ic(lab), nulls[1000], p))
# decade-respecting null for Part 2 (each group keeps distinct tens digits)
m = groups(GROUPS2); sizes = {}
for k in m.values(): sizes[k] = sizes.get(k, 0) + 1
obs = ic([m[x] for x in ct if x in m])
def dec_partition():
    while True:
        nums = list(m.keys()); random.shuffle(nums); mm = {}; ok = True
        order = sorted(sizes, key=lambda k: -sizes[k])
        pool = nums[:]
        for k in order:
            used = set(); take = []
            for n in pool:
                if n // 10 not in used:
                    take.append(n); used.add(n // 10)
                    if len(take) == sizes[k]: break
            if len(take) < sizes[k]: ok = False; break
            for n in take: mm[n] = k; pool.remove(n)
        if ok: return mm
vals = []
for t in range(2000):
    mm = dec_partition(); vals.append(ic([mm[x] for x in ct if x in mm]))
vals.sort()
print("Part2 decade-null: obs %.4f median %.4f p %.3f" % (obs, vals[1000], sum(1 for v in vals if v >= obs)/len(vals)))
