import sys
sys.path.insert(0, ".")
from keys_parts12 import CYCLES1, GROUPS2
from ssc_machine import FIG1
from pilar_table import PILAR
src = {"p1": CYCLES1, "p2": GROUPS2, "f1": FIG1, "pilar": PILAR}[sys.argv[1]]
rep = {}
for k, v in src.items():
    nums = [int(x) for x in (v.split() if isinstance(v, str) else v)]
    for n in nums: rep[n] = min(nums)
ct = [int(x) for x in open("../src/ct3.txt").read().split()]
out = [rep.get(x, x) for x in ct]
print("distinct before", len(set(ct)), "after", len(set(out)), "unknown numbers", len(set(x for x in ct if x not in rep)), file=sys.stderr)
print(" ".join("%02d" % x for x in out))
