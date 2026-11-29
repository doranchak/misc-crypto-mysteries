"""Injective n-gram substitution solver (permutation SA) with word boundaries.
usage: lmsolve2.py corpus transcription [restarts] [iters] [base|full]"""
import sys, math, random
from lmsolve import load_corpus, LM, parse

def run(lm, words, iters, rnd, T0=2.0, T1=0.02):
    classes = sorted({g for w in words for g in w})
    L = len(lm.alpha)
    # positions: class -> letter id (1..L); unused letters pool
    perm = list(range(1, L + 1)); rnd.shuffle(perm)
    key = {c: perm[i % L] for i, c in enumerate(classes)}
    pool = perm[len(classes):] if len(classes) < L else []
    def sc():
        ids = []
        for w in words: ids += [key[g] for g in w] + [0]
        return lm.score_ids(ids[:-1])
    cur = sc(); best = cur; bk = dict(key)
    for it in range(iters):
        T = T0 * (T1 / T0) ** (it / iters)
        a = rnd.choice(classes)
        if pool and rnd.random() < 0.3:
            j = rnd.randrange(len(pool)); old = key[a]; key[a], pool[j] = pool[j], old
            new = sc()
            if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
            else: pool[j] = key[a]; key[a] = old
        else:
            b = rnd.choice(classes)
            if a == b: continue
            key[a], key[b] = key[b], key[a]
            new = sc()
            if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
            else: key[a], key[b] = key[b], key[a]
        if cur > best: best = cur; bk = dict(key)
    return best, bk

if __name__ == '__main__':
    corpus, tx = sys.argv[1], sys.argv[2]
    R = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    I = int(sys.argv[4]) if len(sys.argv) > 4 else 30000
    mode = sys.argv[5] if len(sys.argv) > 5 else 'base'
    text, alpha = load_corpus(corpus)
    lm = LM(text[:3_000_000], alpha)
    words = parse(tx)
    if mode == 'base': words = [[g[0] for g in w] for w in words]
    n = sum(len(w) for w in words)
    out = []
    for r in range(R):
        b, k = run(lm, words, I, random.Random(r))
        pt = ' '.join(''.join(lm.alpha[k[g] - 1] for g in w) for w in words)
        out.append((b, pt, k))
        print(f'[{r}] {b:.1f} ({b/n:.3f}/glyph) {pt}', flush=True)
    b, pt, k = max(out)
    print('BEST', round(b, 1), round(b / n, 3))
    print(pt)
    print({c: lm.alpha[v - 1] for c, v in sorted(k.items())})
