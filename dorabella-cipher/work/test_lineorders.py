"""Line-based reading orders with the true 29/31/27 line breaks."""
import sys, os, json, itertools, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import *
from common import *
D = codes_to_string(USER_CODES)
L = [D[0:29], D[29:60], D[60:87]]
orders = {}
for perm in itertools.permutations(range(3)):
    for revmask in range(8):
        s = "".join(L[k][::-1] if (revmask >> j) & 1 else L[k] for j, k in enumerate(perm))
        orders[f"lines{''.join(map(str, perm))}_rev{revmask:03b}"] = s
null = json.load(open(os.path.join(ROOT, "data", "variants.json")))["orders_null"]
r = run_masc(list(orders.items()), "en", restarts=100, iters=30000)
ro = {k: r[k][0] for k in orders}; m, s = st.mean(null), st.stdev(null)
best = sorted(ro.items(), key=lambda x: -x[1])[:5]
for k, v in best: print(f"{k:18s} {v:6.1f} z={(v-m)/s:.2f}")
import random; rr = random.Random(1); n = len(ro)
fam = [max(rr.choice(null) for _ in range(n)) for _ in range(5000)]
print(f"{n} line orders; P(max of {n} null >= {best[0][1]:.1f}) = {sum(x >= best[0][1] for x in fam)/5000:.3f}")
d = json.load(open(os.path.join(ROOT, "data", "variants.json"))); d["line_orders_true_breaks"] = ro
json.dump(d, open(os.path.join(ROOT, "data", "variants.json"), "w"))
