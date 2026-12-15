"""Stronger columnar search for Pater Scientia: simulated annealing over column keys (both reading directions),
with planted controls (same 171-char control plaintext as pater_search.py) at W = 7..23.
Run: /opt/homebrew/bin/python3.11 pater_columnar_sa.py [Wmin Wmax]"""
import json, os, random, math, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translib import col_perm, apply_dec, apply_enc
from ngram import score
HERE = os.path.dirname(os.path.abspath(__file__))
P = {p['id']: p for p in json.load(open(os.path.join(HERE, '../src/reddit/arcticshift_posts_author_Beileag.json')))['data']}
REAL = P['eaus0l']['selftext'].replace('\xa0', ' ').strip()
CONTROL_PT = ('Group of men. Speculated exitence. Truth will expose them. Truth will harm us. Shepards sheparding for the future. '
              'Illuminated. Wrongfully named. Intent misinterpeted. Succeded and failed.')[:171]

def sa(s, W, inverse, rng, iters=30000, restarts=4):
    N = len(s)
    f = (lambda o: apply_enc(s, col_perm(N, o))) if inverse else (lambda o: apply_dec(s, col_perm(N, o)))
    best = (-1e9, None)
    for _ in range(restarts):
        o = list(range(W)); rng.shuffle(o); cur = score(f(o)); T0 = 0.12 * N * 0.5
        for it in range(iters):
            T = T0 * (1 - it / iters) + 0.01
            o2 = o[:]; m = rng.random()
            if m < 0.4:
                i, j = rng.sample(range(W), 2); o2[i], o2[j] = o2[j], o2[i]
            elif m < 0.75:
                i, j = sorted(rng.sample(range(W + 1), 2)); seg = o2[i:j]; rest = o2[:i] + o2[j:]; k = rng.randrange(len(rest) + 1); o2 = rest[:k] + seg + rest[k:]
            elif m < 0.9:
                i, j = sorted(rng.sample(range(W + 1), 2)); o2[i:j] = o2[i:j][::-1]
            else:
                k = rng.randrange(1, W); o2 = o2[k:] + o2[:k]
            s2 = score(f(o2))
            if s2 >= cur or rng.random() < math.exp((s2 - cur) / T):
                o, cur = o2, s2
                if cur > best[0]: best = (cur, o[:])
    return best[0] / (N - 3), best[1], f(best[1])

if __name__ == '__main__':
    rng = random.Random(7)
    wmin, wmax = (int(sys.argv[1]), int(sys.argv[2])) if len(sys.argv) > 2 else (2, 26)
    out = ['true control plaintext: %.3f/char' % (score(CONTROL_PT) / (len(CONTROL_PT) - 3))]
    for W in (7, 11, 15, 19, 23):
        o = list(range(W)); rng.shuffle(o)
        for inv in (False, True):
            ct = apply_enc(CONTROL_PT, col_perm(171, o)) if not inv else apply_dec(CONTROL_PT, col_perm(171, o))
            sc, key, txt = sa(ct, W, inv, rng)
            out.append('control W=%d%s: best %.3f %s' % (W, ' inverse' if inv else '', sc, 'EXACT' if txt == CONTROL_PT else ''))
            print(out[-1], flush=True)
    for W in range(wmin, wmax + 1):
        for inv in (False, True):
            sc, key, txt = sa(REAL, W, inv, rng)
            out.append('Pater W=%d%s: best %.3f' % (W, ' inverse' if inv else '', sc))
            print(out[-1], flush=True)
    open(os.path.join(HERE, '../results/pater_columnar_sa.txt'), 'w').write('\n'.join(out) + '\n')
