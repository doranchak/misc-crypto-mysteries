"""Dorabella vs. English controls vs. shuffled-Dorabella nulls (MASC solver)."""
import sys, os, json, statistics as st
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from runner import *
from common import *
OUT = os.path.join(ROOT, "data")
R, IT = 100, 30000
D_user = codes_to_string(USER_CODES); D_hauer = codes_to_string(HAUER)
ctl = english_controls(200, seed=7)
cases = [(f"ctl{i}", encipher(p, 5000 + i)) for i, p in enumerate(ctl)]
cases += [("dora_user", D_user), ("dora_hauer", D_hauer)]
cases += [(f"shuf{i}", s) for i, s in enumerate(shuffles(D_user, 200, seed=3))]
r = run_masc(cases, "en", restarts=R, iters=IT, t0=2.0, t1=0.05)
ctl_sc = [r[f"ctl{i}"][0] for i in range(200)]
ctl_acc = [accuracy(ctl[i], r[f"ctl{i}"][1]) for i in range(200)]
sh = [r[f"shuf{i}"][0] for i in range(200)]
res = {"controls": ctl_sc, "controls_acc": ctl_acc, "shuffles": sh,
       "dora_user": r["dora_user"][0], "dora_hauer": r["dora_hauer"][0]}
json.dump(res, open(os.path.join(OUT, "english_masc.json"), "w"))
with open(os.path.join(SCRATCH, "dora_english_best.txt"), "w") as f:
    for k in ("dora_user", "dora_hauer"):
        f.write(f"{k}\t{r[k][0]}\t{r[k][1]}\t{r[k][2]}\n")
m, s = st.mean(sh), st.stdev(sh)
print(f"controls solved {sum(a>=0.8 for a in ctl_acc)}/200, score mean {st.mean(ctl_sc):.1f} min {min(ctl_sc):.1f}")
print(f"shuffles mean {m:.1f} sd {s:.1f} max {max(sh):.1f}")
for k in ("dora_user", "dora_hauer"):
    v = r[k][0]; print(f"{k}: {v:.1f}  z={(v-m)/s:.2f}  shuffles >= it: {sum(x>=v for x in sh)}/200")
