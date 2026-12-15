# Control for the shared-table test: merge a control's homophones (by true letter) down to ~33 symbols.
import sys, random
random.seed(int(sys.argv[2]))
ct = [int(x) for x in open(sys.argv[1] + ".txt").read().split()]
pt = open(sys.argv[1] + ".truth").read().strip()
let = {}
for c, p in zip(ct, pt): let.setdefault(p, set()).add(c)
rep = {}
for p, nums in let.items():
    nums = sorted(nums)
    for n in nums: rep[n] = nums[0]
# un-merge random numbers until 33 symbols
extra = [n for n in rep if rep[n] != n]; random.shuffle(extra)
while len(set(rep.values())) < 33 and extra:
    n = extra.pop(); rep[n] = n
print(" ".join("%02d" % rep[c] for c in ct))
print(len(set(ct)), "->", len(set(rep.values())), file=sys.stderr)
