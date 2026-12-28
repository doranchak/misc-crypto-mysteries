"""Like wsolve.solve, but every symbol maps to a string chosen from its own option list (e.g. vowel clusters
for mark columns).  Moves: change one symbol's option, or swap two symbols' strings when allowed."""
import math, random, collections
def solve(words, lm, options, iters=150000, seed=0, t1=0.05):
    rnd = random.Random(seed)
    syms = sorted({s for w in words for s in w}); si = {s: i for i, s in enumerate(syms)}
    W = [[si[s] for s in w] for w in words]
    opts = [options[s] for s in syms]
    occ = collections.defaultdict(list)
    for j, w in enumerate(W):
        for s in set(w): occ[s].append(j)
    key = [rnd.randrange(len(o)) for o in opts]
    def wstr(j): return ''.join(opts[s][key[s]] for s in W[j])
    ws = [lm.wlp(wstr(j)) for j in range(len(W))]; cur = sum(ws)
    t0 = 0.12 * sum(len(w) for w in W) / 10; best = (cur, list(key))
    for it in range(iters):
        T = t0 * (t1 / t0) ** (it / iters)
        a = rnd.randrange(len(syms))
        if rnd.random() < 0.7:
            old = key[a]; key[a] = rnd.randrange(len(opts[a]))
            if key[a] == old: continue
            aff = occ[a]; new = {j: lm.wlp(wstr(j)) for j in aff}; d = sum(new[j] - ws[j] for j in aff)
            if d >= 0 or rnd.random() < math.exp(d / T):
                for j in aff: ws[j] = new[j]
                cur += d
            else: key[a] = old
        else:
            b = rnd.randrange(len(syms)); sa, sb = opts[a][key[a]], opts[b][key[b]]
            if sa == sb or sb not in opts[a] or sa not in opts[b]: continue
            ka, kb = key[a], key[b]; key[a] = opts[a].index(sb); key[b] = opts[b].index(sa)
            aff = set(occ[a]) | set(occ[b]); new = {j: lm.wlp(wstr(j)) for j in aff}; d = sum(new[j] - ws[j] for j in aff)
            if d >= 0 or rnd.random() < math.exp(d / T):
                for j in aff: ws[j] = new[j]
                cur += d
            else: key[a], key[b] = ka, kb
        if cur > best[0]: best = (cur, list(key))
    return best[0], {syms[i]: opts[i][best[1][i]] for i in range(len(syms))}
