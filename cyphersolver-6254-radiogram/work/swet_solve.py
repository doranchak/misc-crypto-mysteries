"""Fresh recovery of a SWET column order with the frozen swet1921 table.

The substitution table is fixed (src/swet1921/key.tsv); only the transposition is unknown.
For each width w the column order is found by simulated annealing (swap, move and
block-reverse moves) on the language-model score of the decoded Russian (lm.py).
Several messages can be solved jointly when their indicators name the same order code:
the score is then the letter-weighted mean over all of them.

usage: python3 swet_solve.py OUT.json W1[-W2] path1.txt [path2.txt ...]
"""
import json
import math
import random
import sys
from multiprocessing import Pool
from pathlib import Path

import swet
import swet_batch as sb

LM = None


def init():
    global LM
    LM = sb.lm()


def prep(path, length=None):
    p = sb.parse(path)
    body = p["body"]
    ind = swet.indicators(body)
    if length is None:
        cands = [int(x) for x in (ind["c"], ind["e"]) if x.isdigit()]
        length = min(cands, key=lambda L: abs(sb.expected_groups(L)[0] - len(body))) if cands else None
    exp, fill = sb.expected_groups(length)
    if len(body) != exp:
        # pad or trim at the end of the middle so the grid size is right; the masked
        # group costs a few pairs, the caller can refine with delins.py afterwards
        while len(body) < exp:
            body = body[:-3] + ["?????"] + body[-3:]
        while len(body) > exp:
            body = body[:-4] + body[-3:]
    seq = [c for c, _ in swet.stream(body)]
    seq = seq[: len(seq) - fill] if fill else seq
    return seq


def decode_seq(seq, order):
    w = len(order)
    n = len(seq)
    row = [None] * n
    k = 0
    for col in order:
        for i in range(col, n, w):
            row[i] = seq[k]
            k += 1
    out = []
    key = swet.KEY
    for i in range(0, n - 1, 2):
        a, b = row[i], row[i + 1]
        out.append("?" if a == "?" or b == "?" else key.get(a + b, "?"))
    return "".join(out)


def score(seqs, order):
    tot, n = 0.0, 0
    for s in seqs:
        m, k = LM.score(decode_seq(s, order))
        tot += m * k
        n += k
    return tot / max(n, 1)


def neighbour(order, rng):
    o = order[:]
    w = len(o)
    r = rng.random()
    if r < 0.45:
        i, j = rng.sample(range(w), 2)
        o[i], o[j] = o[j], o[i]
    elif r < 0.8:
        i, j = rng.sample(range(w), 2)
        x = o.pop(i)
        o.insert(j, x)
    else:
        i, j = sorted(rng.sample(range(w + 1), 2))
        o[i:j] = o[i:j][::-1]
    return o


def anneal(args):
    seqs, w, seed, iters = args
    init()
    rng = random.Random(seed)
    cur = list(range(w))
    rng.shuffle(cur)
    cs = score(seqs, cur)
    best, bs = cur, cs
    t0, t1 = 0.25, 0.005
    for it in range(iters):
        t = t0 * (t1 / t0) ** (it / iters)
        cand = neighbour(cur, rng)
        s = score(seqs, cand)
        if s >= cs or rng.random() < math.exp((s - cs) / t):
            cur, cs = cand, s
            if cs > bs:
                best, bs = cur, cs
    # final greedy polish: all swaps until no gain
    improved = True
    while improved:
        improved = False
        for i in range(w):
            for j in range(i + 1, w):
                o = best[:]
                o[i], o[j] = o[j], o[i]
                s = score(seqs, o)
                if s > bs + 1e-9:
                    best, bs, improved = o, s, True
    return bs, w, seed, best


def main():
    out = Path(sys.argv[1])
    wr = sys.argv[2]
    w1, w2 = (int(x) for x in wr.split("-")) if "-" in wr else (int(wr), int(wr))
    paths = sys.argv[3:]
    seqs = [prep(p) for p in paths]
    iters = int(__import__("os").environ.get("ITERS", "6000"))
    restarts = int(__import__("os").environ.get("RESTARTS", "4"))
    jobs = [(seqs, w, 1000 * w + r, iters) for w in range(w1, w2 + 1) for r in range(restarts)]
    with Pool(min(16, len(jobs)), initializer=init) as pool:
        res = pool.map(anneal, jobs)
    res.sort(key=lambda x: -x[0])
    init()
    rep = []
    for bs, w, seed, o in res[:8]:
        rep.append(dict(score=round(bs, 4), width=w, seed=seed, order=o,
                        text=[decode_seq(s, o) for s in seqs]))
        print(round(bs, 4), w, o)
        for s in seqs:
            print("   ", decode_seq(s, o)[:120])
    out.write_text(json.dumps(dict(paths=paths, results=rep), ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
