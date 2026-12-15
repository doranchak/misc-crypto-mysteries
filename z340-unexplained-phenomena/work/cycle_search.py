"""Can any reading order restore Z408-strength cycles? Two searches, each repeated on null ciphers:
 (A) 96 'knight-like' lattice paths per 9x17 section: cell of step k = (a*k mod 9, b*k mod 17);
 (B) simulated annealing over the order and direction of the 20 rows."""
import numpy as np, os, sys, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import z340lib as z
from nulls import CS, PL, perm_symbols
LETS = PL.tolist(); NH = {i: len(set(CS[PL == i].tolist())) for i in set(LETS)}
def lru_rate(sym, order):
    last = {}; seenL = {}; hit = n = 0
    for t, p in enumerate(order):
        l = LETS[p]; m = NH[l]
        if m < 2: continue
        x = sym[p]; d = seenL.setdefault(l, {})
        if len(d) == m:
            n += 1; hit += (min(d, key=d.get) == x)
        d[x] = t
    return hit / n
def lattice(a, b):
    o = []
    for base in (0, 9):
        o += [(base + (a * k) % 9) * 17 + (b * k) % 17 for k in range(153)]
    return o + list(range(306, 340))
LAT = [(a, b) for a in (1, 2, 4, 5, 7, 8) for b in range(1, 17)]
def best_lattice(sym):
    v = [lru_rate(sym, lattice(a, b)) for a, b in LAT]; i = int(np.argmax(v)); return v[i], LAT[i]
def rows_from(state):
    perm, dirs = state; o = []
    for r, d in zip(perm, dirs):
        cs = range(16, -1, -1) if d else range(17); o += [r * 17 + c for c in cs]
    return o
def anneal(sym, steps, rng):
    state = (list(range(20)), [0] * 20); cur = lru_rate(sym, rows_from(state)); best = cur
    T0 = 0.03
    for s in range(steps):
        perm, dirs = state[0][:], state[1][:]
        if rng.random() < 0.5:
            i, j = rng.sample(range(20), 2); perm[i], perm[j] = perm[j], perm[i]
        else:
            i = rng.randrange(20); dirs[i] ^= 1
        v = lru_rate(sym, rows_from((perm, dirs)))
        T = T0 * (1 - s / steps) + 1e-4
        if v >= cur or rng.random() < np.exp((v - cur) / T):
            state, cur = (perm, dirs), v; best = max(best, cur)
    return best
if __name__ == '__main__':
    NN = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    steps = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
    rng = random.Random(5); nrng = np.random.default_rng(6)
    real = CS.tolist()
    res = {'lattice_real': best_lattice(real), 'lattice_ptorder_check': lru_rate(real, lattice(1, 2))}
    res['anneal_real'] = anneal(real, steps, rng)
    print('real: best lattice', res['lattice_real'], ' anneal rows', round(res['anneal_real'], 3), flush=True)
    sims = perm_symbols(nrng, NN)
    mod = np.load(os.path.join(z.HERE, '..', 'results', 'model_sims.npy'))[:NN]
    res['lattice_null'] = [best_lattice(s.tolist())[0] for s in sims]
    res['anneal_null'] = [anneal(s.tolist(), steps, rng) for s in sims]
    res['lattice_model'] = [best_lattice(s.tolist())[0] for s in mod]
    res['anneal_model'] = [anneal(s.tolist(), steps, rng) for s in mod]
    for k in ('lattice_null', 'anneal_null', 'lattice_model', 'anneal_model'):
        print(k, 'mean %.3f max %.3f' % (np.mean(res[k]), np.max(res[k])), flush=True)
    json.dump(res, open(os.path.join(z.HERE, '..', 'results', 'cycle_search.json'), 'w'), indent=1)
