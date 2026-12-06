"""Cipher-agnostic sequential statistics: Dorabella vs shuffles vs English-MASC controls."""
import sys, os, json, random, statistics as st
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
from runner import english_controls, merge24

def stats_codes(codes):
    """codes: list of (ori 0-7, arcs 0-2) or plain symbol ids (ori=None)."""
    s = [c for c in codes]
    n = len(s)
    out = {}
    out["doubles"] = sum(s[i] == s[i+1] for i in range(n-1))
    big = Counter(tuple(s[i:i+2]) for i in range(n-1))
    out["rep_bigram_tokens"] = sum(v for v in big.values() if v > 1)
    tri = Counter(tuple(s[i:i+3]) for i in range(n-2))
    out["rep_trigrams"] = sum(1 for v in tri.values() if v > 1)
    # gap-2 repeats  (x ? x)
    out["gap2_same"] = sum(s[i] == s[i+2] for i in range(n-2))
    out["gap3_same"] = sum(s[i] == s[i+3] for i in range(n-3))
    # mean distance to previous occurrence of same symbol
    last = {}; d = []
    for i, x in enumerate(s):
        if x in last: d.append(i - last[x])
        last[x] = i
    out["mean_reuse_gap"] = sum(d) / len(d)
    return out

def stats_geom(codes):
    o = [ORI.index(c[0]) for c in codes]; a = [int(c[1]) for c in codes]
    n = len(codes); out = {}
    steps = [min((o[i+1]-o[i]) % 8, (o[i]-o[i+1]) % 8) for i in range(n-1)]
    for k in range(5): out[f"ori_step{k}"] = steps.count(k)
    out["same_arcs_next"] = sum(a[i] == a[i+1] for i in range(n-1))
    out["ori_runs"] = 1 + sum(o[i] != o[i+1] for i in range(n-1))
    return out

D = USER_CODES
real = {**stats_codes(D), **stats_geom(D)}
rnd = random.Random(11)
sh = []
for _ in range(20000):
    l = D[:]; rnd.shuffle(l); sh.append({**stats_codes(l), **stats_geom(l)})
# English plaintext controls (symbol identity statistics are key-invariant)
ctl = [merge24(p) for p in english_controls(2000, seed=21)]
cs = [stats_codes(list(p)) for p in ctl]
rows = []
for k in real:
    vals = [x[k] for x in sh]; m = st.mean(vals); s = st.stdev(vals)
    pge = sum(v >= real[k] for v in vals) / len(vals); ple = sum(v <= real[k] for v in vals) / len(vals)
    cm = st.mean([x[k] for x in cs]) if k in cs[0] else None
    rows.append((k, real[k], m, s, pge, ple, cm))
    print(f"{k:18s} dora={real[k]:7.2f} shuffle={m:6.2f}±{s:4.2f}  P(sh>=)={pge:.4f} P(sh<=)={ple:.4f}  english={cm if cm is None else round(cm,2)}")
json.dump(rows, open(os.path.join(ROOT, "data", "structure.json"), "w"))
