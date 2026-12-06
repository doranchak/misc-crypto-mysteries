"""Step 8: AZdecrypt-style simulated annealing for a simple substitution, word breaks kept
(word-aware char 5-gram LM). Calibration: 20 planted controls (English, random key) and
20+20 nulls (English-like gibberish; shuffles of the scroll's own letters)."""
import sys, json, random, math, time
sys.path.insert(0, '.')
from common import *
import numpy as np
lm = CharLM(); V = 27; LP = lm.lp

def prep(words):
    syms = sorted(set(''.join(words))); si = {c: i for i, c in enumerate(syms)}
    seq = []
    for w in words: seq += [si[c] for c in w] + [-1]
    seq = np.array([-1, -1, -1, -1] + seq)            # leading spaces + trailing space
    return syms, seq

def score(seq, key):
    a = np.where(seq < 0, 0, key[np.maximum(seq, 0)])
    k = (((a[:-4] * V + a[1:-3]) * V + a[2:-2]) * V + a[3:-1]) * V + a[4:]
    return float(LP[k].sum())

def anneal(words, rnd, iters=12000, restarts=8, homo=False):
    syms, seq = prep(words); n = len(syms); L = len(seq)
    best_all = (-1e9, None)
    for r in range(restarts):
        perm = list(range(1, 27)); rnd.shuffle(perm)
        key = np.array(perm[:n] + [0] * 0); pool = perm[n:]   # unused plaintext letters
        cur = score(seq, key); T0, T1 = 0.12 * L, 0.05
        best = (cur, key.copy())
        for it in range(iters):
            T = T0 * (T1 / T0) ** (it / iters)
            if homo:
                i = rnd.randrange(n); old = key[i]; key[i] = rnd.randrange(1, 27); new = score(seq, key)
                if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
                else: key[i] = old
            elif pool and rnd.random() < 0.3:
                i = rnd.randrange(n); j = rnd.randrange(len(pool))
                old = key[i]; key[i] = pool[j]; new = score(seq, key)
                if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new; pool[j] = old
                else: key[i] = old
            else:
                i, j = rnd.sample(range(n), 2)
                key[i], key[j] = key[j], key[i]; new = score(seq, key)
                if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
                else: key[i], key[j] = key[j], key[i]
            if cur > best[0]: best = (cur, key.copy())
        if best[0] > best_all[0]: best_all = best
    s, key = best_all
    m = {c: A[key[i] - 1] for i, c in enumerate(syms)}
    dec = [''.join(m[c] for c in w) for w in words]
    return s / (len(seq) - 3), dec

if __name__ == '__main__':
    HOMO = len(sys.argv) > 2 and sys.argv[2] == 'homo'
    _an = anneal
    def anneal(w, r, iters=12000, restarts=8): return _an(w, r, iters, restarts, HOMO)
    rnd = random.Random(17); t0 = time.time()
    corpus = load_corpus(); gib = Gibberish(seed=44)
    NC = int(sys.argv[1]) if len(sys.argv) > 1 else 20
    out = {}
    s, dec = anneal(CT_WORDS, rnd, iters=30000, restarts=30)
    out['scroll'] = dict(score=s, cover=dict_cover(dec), decode=dec)
    print(f'scroll best {s:.3f}  cover {dict_cover(dec):.2f}  ({time.time() - t0:.0f}s)', flush=True)
    ctrl = []
    for pt in english_samples(corpus, NC, seed=31):
        p = list(A); rnd.shuffle(p); key = dict(zip(A, p))
        ct = [''.join(key[c] for c in w) for w in pt]
        sc, d = anneal(ct, rnd)
        acc = sum(a == b for x, y in zip(d, pt) for a, b in zip(x, y)) / sum(map(len, pt))
        ctrl.append(dict(score=sc, acc=acc))
    print('controls: mean score %.3f, solved(>=90%% letters) %d/%d, mean acc %.2f' % (
        np.mean([c['score'] for c in ctrl]), sum(c['acc'] >= .9 for c in ctrl), NC, np.mean([c['acc'] for c in ctrl])), flush=True)
    ng = [anneal(gib.text(), rnd)[0] for _ in range(NC)]
    def shuf():
        t = list(CT); rnd.shuffle(t); o, i = [], 0
        for w in CT_WORDS: o.append(''.join(t[i:i + len(w)])); i += len(w)
        return o
    ns = [anneal(shuf(), rnd)[0] for _ in range(NC)]
    print(f'gibberish null {np.mean(ng):.3f}±{np.std(ng):.3f} max {max(ng):.3f}; shuffled-scroll null {np.mean(ns):.3f}±{np.std(ns):.3f} max {max(ns):.3f}  ({time.time() - t0:.0f}s)')
    out.update(controls=ctrl, null_gib=ng, null_shuf=ns)
    json.dump(out, open('out_sa_homophonic.json' if HOMO else 'out_sa_monosub.json', 'w'), indent=1)
