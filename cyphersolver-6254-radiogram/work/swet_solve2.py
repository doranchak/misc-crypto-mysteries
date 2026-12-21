"""Fresh SWET column-order recovery, table fixed (numpy; run with a Python that has numpy).

Objective for the search: mean log P(pair_j | pair_j-1) under a pair bigram model built
from the pair ledgers of the 115 swet1921 messages (src/swet1921/pairs/*.tsv,
interpolated with the pair unigram). Unassigned pairs 00 and 61 are thereby penalised.
The winning orders are then re-scored with the character 5-gram model (lm.py), which is
the score reported and compared with controls.

Several transcriptions can be solved jointly (same order assumed): pass several paths.

usage: python swet_solve2.py OUT.json WIDTHS path [path ...]
       WIDTHS like 22 or 14-32 or 20,22,26
env:   ITERS (default 150000), RESTARTS (default 6), PROCS (default 16), SHUFFLE=1 for a
       control run on the same groups shuffled (indicator and terminal groups kept).
"""
import json
import math
import os
import random
import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np

import swet
import swet_batch as sb

HERE = Path(__file__).resolve().parent
_st = np.load(HERE / "pairstats.npz")
U, B = _st["U"], _st["B"]
lam = 0.7
Pu = U[:100] / U[:100].sum()
rows = B[:100, :100].sum(1, keepdims=True)
LB = np.zeros((101, 101))
LB[:100, :100] = np.log(lam * B[:100, :100] / rows + (1 - lam) * Pu[None, :])
LU = np.zeros(101)
LU[:100] = np.log(Pu)


def body_of(path, length=None, shuffle_seed=None):
    p = sb.parse(path)
    body = list(p["body"])
    ind = swet.indicators(body)
    if length is None:
        cands = [int(x) for x in (ind["c"], ind["e"], ind["b"]) if x.isdigit() and 100 <= int(x) <= 998]
        length = (min(cands, key=lambda L: abs(sb.expected_groups(L)[0] - len(body)))
                  if cands else (len(body) - 2) * 5 - 10)
    exp, fill = sb.expected_groups(length)
    if abs(len(body) - exp) > 3:  # indicator length unusable: use the body
        length = (len(body) - 2) * 5 - 10
        exp, fill = sb.expected_groups(length)
        if p["body"][-1].endswith("0000"):
            fill = 4
        elif p["body"][-1].endswith("000"):
            fill = 3
        length -= fill
        exp, fill = sb.expected_groups(length)
    while len(body) < exp:
        body = body[:-3] + ["?????"] + body[-3:]
    while len(body) > exp:
        body = body[:-4] + body[-3:]
    if shuffle_seed is not None:
        rng = random.Random(shuffle_seed)
        mid = body[10:-3]
        rng.shuffle(mid)
        body = body[:10] + mid + body[-3:]
    return body, length, fill


def seq_of(body, fill):
    s = [c for c, _ in swet.stream(body)]
    s = s[: len(s) - fill] if fill else s
    return np.array([int(c) if c.isdigit() else -1 for c in s], dtype=np.int16)


class Msg:
    def __init__(self, seq):
        self.seq = seq
        self.L = len(seq)
        self.cache = {}

    def cols(self, w):
        if w not in self.cache:
            self.cache[w] = [np.arange(c, self.L, w) for c in range(w)]
        return self.cache[w]

    def pairs(self, order):
        pos = np.concatenate([self.cols(len(order))[c] for c in order])
        row = np.empty(self.L, dtype=np.int16)
        row[pos] = self.seq
        m = self.L - (self.L & 1)
        a, b = row[0:m:2], row[1:m:2]
        p = a * 10 + b
        p[(a < 0) | (b < 0)] = 100
        return p


def pscore(msgs, order):
    tot, n = 0.0, 0
    for m in msgs:
        p = m.pairs(order)
        v = (p[:-1] < 100) & (p[1:] < 100)
        tot += LB[p[:-1], p[1:]][v].sum()
        n += int(v.sum())
    return tot / max(n, 1)


def text_of(msg, order):
    return "".join("?" if x == 100 else swet.KEY.get(f"{x:02d}", "?") for x in msg.pairs(order))


def neighbour(o, rng):
    o = o[:]
    w = len(o)
    r = rng.random()
    if r < 0.3:
        i, j = rng.sample(range(w), 2)
        o[i], o[j] = o[j], o[i]
    elif r < 0.55:
        i, j = rng.sample(range(w), 2)
        o.insert(j, o.pop(i))
    elif r < 0.65:
        i, j = sorted(rng.sample(range(w + 1), 2))
        o[i:j] = o[i:j][::-1]
    elif r < 0.9:  # move a segment of the plaintext row (relabel columns)
        even = (w % 2 == 0) and rng.random() < 0.7
        if even:
            h = w // 2
            i, j = sorted(rng.sample(range(h + 1), 2))
            i, j = 2 * i, 2 * j
            k = 2 * rng.randrange(h - (j - i) // 2 + 1)
        else:
            i, j = sorted(rng.sample(range(w + 1), 2))
            k = rng.randrange(w - (j - i) + 1)
        labels = list(range(w))
        seg = labels[i:j]
        rest = labels[:i] + labels[j:]
        new = rest[:k] + seg + rest[k:]
        pos = {lab: p for p, lab in enumerate(new)}
        o = [pos[c] for c in o]
    elif r < 0.95:  # move a block
        i, j = sorted(rng.sample(range(w + 1), 2))
        blk = o[i:j]
        rest = o[:i] + o[j:]
        k = rng.randrange(len(rest) + 1)
        o = rest[:k] + blk + rest[k:]
    else:  # cyclic relabelling of the plaintext columns (row rotation)
        sh = rng.choice((-2, -1, 1, 2))
        o = [(c + sh) % w for c in o]
    return o


def anneal(args):
    seqs, w, seed, iters, start = args
    msgs = [Msg(s) for s in seqs]
    rng = random.Random(seed)
    cur = list(start) if start else rng.sample(range(w), w)
    cs = pscore(msgs, cur)
    best, bs = cur[:], cs
    t0, t1 = 0.08, 0.002
    for it in range(iters):
        t = t0 * (t1 / t0) ** (it / iters)
        cand = neighbour(cur, rng)
        s = pscore(msgs, cand)
        if s >= cs or rng.random() < math.exp((s - cs) / t):
            cur, cs = cand, s
            if cs > bs:
                best, bs = cur[:], cs
    improved = True
    while improved:
        improved = False
        for sh in range(1, w):
            o = [(c + sh) % w for c in best]
            s = pscore(msgs, o)
            if s > bs + 1e-12:
                best, bs, improved = o, s, True
        for i in range(w):
            for j in range(w):
                if i == j:
                    continue
                o = best[:]
                o.insert(j, o.pop(i))
                s = pscore(msgs, o)
                if s > bs + 1e-12:
                    best, bs, improved = o, s, True
    return bs, w, seed, best


def widths(spec):
    out = []
    for part in spec.split(","):
        if "-" in part:
            a, b = part.split("-")
            out += list(range(int(a), int(b) + 1))
        else:
            out.append(int(part))
    return out


def solve(paths, ws, iters=150000, restarts=6, procs=16, shuffle=None, lengths=None):
    bodies = [body_of(p, (lengths or {}).get(p), shuffle) for p in paths]
    seqs = [seq_of(b, f) for b, L, f in bodies]
    jobs = [(seqs, w, 7919 * w + r, iters, None) for w in ws for r in range(restarts)]
    with Pool(min(procs, len(jobs))) as pool:
        res = pool.map(anneal, jobs)
    res.sort(key=lambda x: -x[0])
    lm = sb.lm()
    msgs = [Msg(s) for s in seqs]
    out = []
    seen = set()
    for bs, w, seed, o in res:
        if tuple(o) in seen:
            continue
        seen.add(tuple(o))
        texts = [text_of(m, o) for m in msgs]
        lms = [lm.score(t)[0] for t in texts]
        out.append(dict(pair_score=round(bs, 4), lm=[round(x, 4) for x in lms], width=w,
                        order=o, texts=texts))
        if len(out) >= 10:
            break
    return dict(paths=[str(p) for p in paths], lengths=[L for _, L, _ in bodies],
                fills=[f for _, _, f in bodies], shuffle=shuffle, results=out)


def main():
    out = Path(sys.argv[1])
    ws = widths(sys.argv[2])
    paths = sys.argv[3:]
    r = solve(paths, ws, int(os.environ.get("ITERS", 150000)), int(os.environ.get("RESTARTS", 6)),
              int(os.environ.get("PROCS", 16)),
              int(os.environ["SHUFFLE"]) if os.environ.get("SHUFFLE") else None)
    out.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")
    for x in r["results"][:5]:
        print(x["pair_score"], x["lm"], x["width"], x["order"])
        for t in x["texts"]:
            print("    ", t[:120])


if __name__ == "__main__":
    main()
