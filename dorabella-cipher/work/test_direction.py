"""Directionality: solver score forward minus reversed, for noisy English MASC controls, Dorabella, shuffles."""
import sys, os, json, random, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import *
from common import *
D = codes_to_string(USER_CODES)
ctl = english_controls(100, seed=61)
cases = []
for q in [0.0, 0.10, 0.15, 0.20]:
    for i, p in enumerate(ctl):
        c = list(encipher(p, 9100 + i)); rnd = random.Random(i * 13 + int(q * 100)); alph = sorted(set(c))
        for j in range(len(c)):
            if rnd.random() < q: c[j] = rnd.choice([a for a in alph if a != c[j]])
        c = "".join(c); cases += [(f"f{q}_{i}", c), (f"r{q}_{i}", c[::-1])]
SH = shuffles(D, 200, seed=8)
for i, s in enumerate(SH): cases += [(f"fs_{i}", s), (f"rs_{i}", s[::-1])]
cases += [("fd", D), ("rd", D[::-1])]
# repeat Dorabella a few times with different seeds to get solver jitter
r = run_masc(cases, "en", restarts=150, iters=30000)
out = {}
for q in [0.0, 0.10, 0.15, 0.20]:
    d = [r[f"f{q}_{i}"][0] - r[f"r{q}_{i}"][0] for i in range(100)]
    f = [r[f"f{q}_{i}"][0] for i in range(100)]
    out[q] = {"fwd": f, "delta": d}
    print(f"English noise {q:.2f}: fwd mean {st.mean(f):6.1f}  fwd-rev mean {st.mean(d):5.2f} sd {st.stdev(d):4.2f}  P(delta<=dora)={sum(x <= r['fd'][0]-r['rd'][0] for x in d)/100:.2f}")
ds = [r[f"fs_{i}"][0] - r[f"rs_{i}"][0] for i in range(200)]
out["shuffle_delta"] = ds
out["dora"] = [r["fd"][0], r["rd"][0]]
print(f"shuffles: fwd-rev mean {st.mean(ds):5.2f} sd {st.stdev(ds):4.2f}")
print(f"Dorabella: fwd {r['fd'][0]:.2f} rev {r['rd'][0]:.2f} delta {r['fd'][0]-r['rd'][0]:.2f}")
json.dump(out, open(os.path.join(ROOT, "data", "direction.json"), "w"))
