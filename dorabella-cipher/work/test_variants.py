"""Noise tolerance, homophonic controls, reading orders (English 5-gram LM)."""
import sys, os, json, random, statistics as st
from math import gcd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import *
from common import *
OUT = {}
D = codes_to_string(USER_CODES)
ctl = english_controls(100, seed=41)

# 1. substitution noise (transcription / encipherment slips) on English MASC controls
cases = []
for q in [0.05, 0.10, 0.15, 0.20, 0.30]:
    for i, p in enumerate(ctl):
        c = list(encipher(p, 9000 + i)); rnd = random.Random(i * 7 + int(q * 100))
        alph = sorted(set(c))
        for j in range(len(c)):
            if rnd.random() < q: c[j] = rnd.choice([a for a in alph if a != c[j]])
        cases.append((f"n{q}_{i}", "".join(c)))
r = run_masc(cases, "en", restarts=100, iters=30000)
OUT["noise"] = {}
for q in [0.05, 0.10, 0.15, 0.20, 0.30]:
    sc = [r[f"n{q}_{i}"][0] for i in range(len(ctl))]; acc = [accuracy(ctl[i], r[f"n{q}_{i}"][1]) for i in range(len(ctl))]
    OUT["noise"][q] = {"scores": sc, "acc": acc}
    print(f"noise {q:.2f}: score mean {st.mean(sc):6.1f} min {min(sc):6.1f}  readable(>=70%) {sum(a>=0.7 for a in acc)}/100  scores<=121.9: {sum(s<=121.9 for s in sc)}")

# 2. homophonic English with 20 symbols (frequent letters get extra homophones)
def homophonic(p, seed, nsym=20):
    p = merge24(p); rnd = random.Random(seed)
    from collections import Counter
    cnt = Counter(p); letters = sorted(cnt, key=lambda x: -cnt[x])
    if len(letters) > nsym: return None
    homs = {l: 1 for l in letters}
    while sum(homs.values()) < nsym:
        l = max(letters, key=lambda x: cnt[x] / homs[x]); homs[l] += 1
    syms = list(SYMCH[:nsym]); rnd.shuffle(syms); k = 0; table = {}
    for l in letters: table[l] = syms[k:k + homs[l]]; k += homs[l]
    return "".join(rnd.choice(table[ch]) for ch in p)
hcases = []; hplain = {}
for i, p in enumerate(english_controls(160, seed=43)):
    h = homophonic(p, 100 + i)
    if h: hcases.append((f"h{i}", h)); hplain[f"h{i}"] = p
hcases = hcases[:100]
shuf = [(f"s{i}", s) for i, s in enumerate(shuffles(D, 200, seed=5))]
OUT["homophonic"] = {}
for mode, inj, ent in [("injective", 1, 0.0), ("free", 0, 0.75)]:
    r = run_masc(hcases + [("dora", D)] + shuf, "en", restarts=100, iters=40000, inj=inj, ent=ent)
    sc = [r[c][0] for c, _ in hcases]; acc = [accuracy(hplain[c], r[c][1]) for c, _ in hcases]
    sh = [r[f"s{i}"][0] for i in range(200)]; m, s = st.mean(sh), st.stdev(sh)
    OUT["homophonic"][mode] = {"scores": sc, "acc": acc, "shuffles": sh, "dora": r["dora"][0]}
    with open(os.path.join(SCRATCH, f"best_homophonic_{mode}.txt"), "w") as f: f.write(f"{r['dora'][0]}\t{r['dora'][1]}\t{r['dora'][2]}\n")
    print(f"homophonic/{mode}: controls readable(>=70%) {sum(a>=0.7 for a in acc)}/{len(acc)} score mean {st.mean(sc):.1f} min {min(sc):.1f} | shuffles {m:.1f}±{s:.1f} | dora {r['dora'][0]:.1f} z={(r['dora'][0]-m)/s:.2f} | controls<=dora {sum(x<=r['dora'][0] for x in sc)}")

# 3. reading orders
L = [D[0:29], D[29:58], D[58:87]]
orders = {"forward": D, "reversed": D[::-1]}
import itertools
for perm in itertools.permutations(range(3)):
    if perm != (0, 1, 2): orders["lines" + "".join(map(str, perm))] = "".join(L[k] for k in perm)
orders["boustrophedon"] = L[0] + L[1][::-1] + L[2]
orders["columns_down"] = "".join(L[r][c] for c in range(29) for r in range(3))
orders["columns_up"] = "".join(L[r][c] for c in range(29) for r in (2, 1, 0))
for k in range(2, 86):
    if gcd(k, 87) == 1: orders[f"decimate{k}"] = "".join(D[(i * k) % 87] for i in range(87))
for rails in range(2, 7):  # rail-fence decryption read-off
    n = 87; pat = []; rr, d = 0, 1
    for i in range(n):
        pat.append(rr); rr += d
        if rr == rails - 1 or rr == 0: d = -d
    idx = sorted(range(n), key=lambda i: (pat[i], i)); res = [None] * n
    for j, i in enumerate(idx): res[i] = D[j]
    orders[f"railfence{rails}"] = "".join(res)
for w in range(2, 30):   # read as columns of a w-wide grid written row-wise
    orders[f"grid{w}_cols"] = "".join(D[r * w + c] for c in range(w) for r in range((87 + w - 1) // w) if r * w + c < 87)
big_null = [(f"N{i}", s) for i, s in enumerate(shuffles(D, 1500, seed=77))]
r = run_masc([(k, v) for k, v in orders.items()] + big_null, "en", restarts=100, iters=30000)
null = sorted(r[f"N{i}"][0] for i in range(1500)); m, s = st.mean(null), st.stdev(null)
ro = {k: r[k][0] for k in orders}
OUT["orders"] = ro; OUT["orders_null"] = null
best = sorted(ro.items(), key=lambda x: -x[1])[:8]
print(f"reading orders: {len(ro)} tried; null {m:.1f}±{s:.1f}, null max {null[-1]:.1f}")
for k, v in best: print(f"   {k:14s} {v:6.1f}  z={(v-m)/s:.2f}  null>= {sum(x>=v for x in null)}/1500")
nfam = len(ro); import random as R_; rr_ = R_.Random(0)
famnull = [max(rr_.choice(null) for _ in range(nfam)) for _ in range(5000)]
print(f"family-wise: P(max of {nfam} null readings >= best non-forward {best[0][1]:.1f}) = {sum(x>=best[0][1] for x in famnull)/5000:.3f}")
json.dump(OUT, open(os.path.join(ROOT, "data", "variants.json"), "w"))
