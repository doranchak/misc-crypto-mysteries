import numpy as np, os, sys, json, random, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from policies import POLICIES
import fingerprint as fp
def runlen17(sym):
    L = []
    for i in range(340):
        seen = set(); j = i
        while j < 340 and sym[j] not in seen: seen.add(sym[j]); j += 1
        L.append(j - i)
    return sum(1 for x in L if x == 17), sum(1 for x in L if x >= 17)
NS = int(sys.argv[1]) if len(sys.argv) > 1 else 400
act = dict(fp.ACTUAL); act['run17'], act['run_ge17'] = runlen17(z.C)
res = {'actual': act, 'policies': {}}
for name, fn in POLICIES.items():
    rng = random.Random(hash(name) & 0xffff)
    t0 = time.time(); rows = []
    for i in range(NS):
        s = fn(rng)
        f = fp.fingerprint(s, pivots=(i < NS))
        f['run17'], f['run_ge17'] = runlen17(s)
        rows.append(f)
    summ = {}
    for k in act:
        v = np.array([r[k] for r in rows], dtype=float)
        summ[k] = dict(mean=float(v.mean()), sd=float(v.std()), q025=float(np.quantile(v, .025)), q975=float(np.quantile(v, .975)),
                       pct=float((v < act[k]).mean() + 0.5 * (v == act[k]).mean()))
    res['policies'][name] = summ
    bad = [k for k in act if not (0.025 <= summ[k]['pct'] <= 0.975)]
    print(f'{name:45s} {time.time()-t0:5.1f}s  misfits({len(bad)}): ' + ', '.join(f"{k}={summ[k]['mean']:.2f}" for k in bad), flush=True)
json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'policies.json'), 'w'), indent=1)
print('actual', act)
