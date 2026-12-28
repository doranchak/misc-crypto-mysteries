"""General letter-for-letter substitution test: HMM decipherment by EM.

Hidden chain = English letters under a fixed trigram model (trained on the Gutenberg baseline).
Emission table P(cipher letter | plain letter) is free and learned by Baum-Welch, so it can express
one-to-one, homophonic AND many-to-one keys (several plain letters sharing one cipher letter, the only
kind of substitution that raises the IC of English from 0.065 towards the observed 0.097).
Score = best log-likelihood per letter over restarts. Each text is compared with first-order Markov
surrogates of itself (same bigram counts, nothing deeper): English hidden under any such key gains a
clear margin over its surrogates; text with no language underneath does not.

Run (from the report folder):
  /opt/homebrew/bin/python3.11 -I work/hmm_em.py CORPUS_DIR
Writes results/hmm_em.txt and results/hmm_em.json (scores and accuracies only).
"""
import glob
import json
import os
import random
import sys
import zlib
from collections import defaultdict

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import LETTERS, N, ROOT, ABC, english_letters, ic

CORP = sys.argv[1]
RESTARTS = int(os.environ.get('HMM_RESTARTS', 12))
ITERS = int(os.environ.get('HMM_ITERS', 80))
rng = random.Random(8)
nrng = np.random.default_rng(8)
EN = ''.join(english_letters(sorted(glob.glob(os.path.join(CORP, '*.txt')))))
a = np.frombuffer(EN.encode(), dtype=np.uint8) - 65

# interpolated trigram model P(c | a, b)
c3 = np.zeros((26, 26, 26))
np.add.at(c3, (a[:-2], a[1:-1], a[2:]), 1)
c2 = c3.sum(0)                     # (b, c)
c1 = c2.sum(0)
p1 = c1 / c1.sum()
p2 = (c2 + 0.1) / (c2 + 0.1).sum(1, keepdims=True)
den3 = c3.sum(2, keepdims=True)
p3 = np.where(den3 > 0, c3 / np.maximum(den3, 1), 0)
T = 0.85 * p3 + 0.12 * p2[None, :, :] + 0.03 * p1[None, None, :]
T /= T.sum(2, keepdims=True)
P2joint = c2 / c2.sum()            # initial (b, c) pair distribution


def em(obs, V, restarts=RESTARTS, iters=ITERS):
    L = len(obs)
    best = (-1e18, None, None)
    for r in range(restarts):
        E = nrng.dirichlet(np.ones(V), size=26)          # (26 plain, V cipher)
        for it in range(iters):
            # forward over pair states (b, c); position t emits from c
            al = np.empty((L, 26, 26))
            sc = np.empty(L)
            x = P2joint * E[:, obs[0]][None, :]
            sc[0] = x.sum()
            al[0] = x / sc[0]
            for t in range(1, L):
                x = np.einsum('ab,abc->bc', al[t - 1], T) * E[:, obs[t]][None, :]
                sc[t] = x.sum()
                al[t] = x / sc[t]
            ll = np.log(sc).sum()
            # backward
            be = np.ones((26, 26))
            cnt = np.zeros((26, V))
            g = al[L - 1] * be
            cnt[:, obs[L - 1]] += g.sum(0)
            post = np.empty((L, 26))
            post[L - 1] = g.sum(0)
            for t in range(L - 1, 0, -1):
                # beta_{t-1}(a,b) = sum_c T(a,b,c) E(c, o_t) beta_t(b,c) / sc[t]
                y = be * E[:, obs[t]][None, :]
                be = np.einsum('abc,bc->ab', T, y) / sc[t]
                g = al[t - 1] * be
                post[t - 1] = g.sum(0)
                cnt[:, obs[t - 1]] += g.sum(0)
            E = (cnt + 1e-6) / (cnt + 1e-6).sum(1, keepdims=True)
        if ll > best[0]:
            best = (ll, E.copy(), post.argmax(1))
    return best[0] / L, best[2]


def surrogate(text):
    nxt = defaultdict(list)
    for x, y in zip(text, text[1:]):
        nxt[x].append(y)
    out = [text[0]]
    while len(out) < len(text):
        out.append(rng.choice(nxt[out[-1]]) if nxt[out[-1]] else rng.choice(text))
    return ''.join(out)


def _unused_score(text, truth=None, nsur=4):
    syms = sorted(set(text))
    obs = np.array([syms.index(c) for c in text])
    ll, dec = em(obs, len(syms))
    acc = None
    if truth:
        acc = float(np.mean([ABC[d] == t for d, t in zip(dec, truth)]))
    sur = []
    for _ in range(nsur):
        s = surrogate(text)
        ss = sorted(set(s))
        sur.append(em(np.array([ss.index(c) for c in s]), len(ss))[0])
    return dict(ll=ll, sur_mean=float(np.mean(sur)), sur_max=float(np.max(sur)),
                margin=ll - float(np.mean(sur)), acc=acc, symbols=len(syms), ic=ic(text))


def prose_window():
    while True:
        i = rng.randrange(len(EN) // 20, len(EN) - N)
        w = EN[i:i + N]
        if ic(w) < 0.08:
            return w


def em_job(job):
    tag, text = job
    syms = sorted(set(text))
    global nrng
    nrng = np.random.default_rng(zlib.crc32(tag.encode()))
    ll, dec = em(np.array([syms.index(c) for c in text]), len(syms))
    return tag, ll, ''.join(ABC[d] for d in dec)


texts = [('cipher', LETTERS, None), ('cipher_reversed', LETTERS[::-1], None)]
for k in range(4):
    pt = prose_window()
    key = list(ABC)
    rng.shuffle(key)
    texts.append((f'english_mono_{k}', ''.join(key[ABC.index(c)] for c in pt), pt))
for nsym in (14, 10):
    for k in range(3):
        pt = prose_window()
        f = {c: (i if i < nsym else rng.randrange(nsym)) for i, c in enumerate(rng.sample(ABC, 26))}
        texts.append((f'english_many2one{nsym}_{k}', ''.join(ABC[f[c]] for c in pt), pt))
for k in range(3):
    L_ = list(LETTERS)
    rng.shuffle(L_)
    texts.append((f'cipher_shuffled_{k}', ''.join(L_), None))
jobs = []
for tag, text, _ in texts:
    jobs.append((tag, text))
    for j in range(4):
        jobs.append((f'{tag}#sur{j}', surrogate(text)))

if __name__ == '__main__':
    import multiprocessing as mp
    os.environ.setdefault('OMP_NUM_THREADS', '1')
    with mp.Pool(16) as pool:
        res = {t: (ll, dec) for t, ll, dec in pool.map(em_job, jobs)}
    rows = []
    for tag, text, truth in texts:
        ll, dec = res[tag]
        sur = [res[f'{tag}#sur{j}'][0] for j in range(4)]
        acc = float(np.mean([d == t for d, t in zip(dec, truth)])) if truth else None
        rows.append(dict(tag=tag, ll=ll, sur_mean=float(np.mean(sur)), sur_max=float(np.max(sur)),
                         margin=ll - float(np.mean(sur)), acc=acc, symbols=len(set(text)), ic=ic(text)))
    out = [f'HMM-EM decipherment, English trigram hidden chain, free emission table, {RESTARTS} restarts x '
           f'{ITERS} EM iterations; surrogates = 4 first-order Markov resamples of each text',
           f'{"input":26s} {"sym":>3s} {"IC":>7s} {"LL/letter":>9s} {"surr.mean":>9s} {"surr.max":>9s} '
           f'{"margin":>8s} {"accuracy":>8s}']
    for r in rows:
        out.append(f'{r["tag"]:26s} {r["symbols"]:3d} {r["ic"]:7.4f} {r["ll"]:9.4f} {r["sur_mean"]:9.4f} '
                   f'{r["sur_max"]:9.4f} {r["margin"]:+8.4f} {"" if r["acc"] is None else format(r["acc"], ".3f"):>8s}')
    open(os.path.join(ROOT, 'results', 'hmm_em.txt'), 'w').write('\n'.join(out) + '\n')
    json.dump(rows, open(os.path.join(ROOT, 'results', 'hmm_em.json'), 'w'), indent=1)
