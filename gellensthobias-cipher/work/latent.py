"""Latent-split SA: ambiguous classes' occurrences choose sub-class (A/B) or NULL (connector);
key maps sub-classes to letters (injective over all sub-classes). Compare with shuffled control."""
import sys, random, math, re
import numpy as np
from lmsolve import load_corpus, parse
from fastlm import SLM
tx, corp = sys.argv[1], sys.argv[2]; R = int(sys.argv[3]); I = int(sys.argv[4])
AMB = set(sys.argv[5]); NULLOK = set(sys.argv[6]); NULLPEN = float(sys.argv[7]) if len(sys.argv) > 7 else 2.0
text, alpha = load_corpus(corp); lm = SLM(text[:2_500_000], alpha); L = len(alpha)
words = [[g[0] for g in w] for w in parse(tx)]
def run(words, seed):
    rnd = random.Random(seed)
    occ = [(wi, gi) for wi, w in enumerate(words) for gi, g in enumerate(w) if g in AMB]
    sub = {o: rnd.choice('AB') for o in occ}
    classes = sorted({g for w in words for g in w if g not in AMB} | {g + s for g in AMB for s in 'AB'})
    perm = list(range(1, L + 1)); rnd.shuffle(perm)
    key = {c: perm[i % L] for i, c in enumerate(classes)}
    def seqids():
        ids = []
        for wi, w in enumerate(words):
            for gi, g in enumerate(w):
                if g in AMB:
                    s = sub[(wi, gi)]
                    if s == 'N': continue
                    ids.append(key[g + s])
                else: ids.append(key[g])
            ids.append(0)
        return np.array(ids[:-1])
    def sc():
        nn = sum(1 for o in occ if sub[o] == 'N')
        return lm.score(seqids()) - NULLPEN * nn
    cur = sc(); best = cur; bstate = (dict(key), dict(sub))
    for it in range(I):
        T = 1.5 * (0.02 / 1.5) ** (it / I)
        r = rnd.random()
        if r < 0.45:   # key move
            a = rnd.choice(classes); old = key[a]
            if rnd.random() < 0.5:
                b = rnd.choice(classes); key[a], key[b] = key[b], key[a]; undo = ('swap', a, b)
            else:
                v = rnd.randrange(L) + 1; owner = [c for c in classes if key[c] == v]
                if owner: key[owner[0]] = old
                key[a] = v; undo = ('set', a, old, owner[0] if owner else None, v)
        else:          # occurrence move
            o = rnd.choice(occ); old = sub[o]
            ch = ['A', 'B'] + (['N'] if words[o[0]][o[1]] in NULLOK else [])
            sub[o] = rnd.choice([c for c in ch if c != old]); undo = ('occ', o, old)
        new = sc()
        if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
        else:
            if undo[0] == 'swap': key[undo[1]], key[undo[2]] = key[undo[2]], key[undo[1]]
            elif undo[0] == 'set':
                _, a, old, own, v = undo; key[a] = old
                if own: key[own] = v
            else: sub[undo[1]] = undo[2]
        if cur > best: best = cur; bstate = (dict(key), dict(sub))
    key, sub = bstate
    out = []
    for wi, w in enumerate(words):
        s = ''
        for gi, g in enumerate(w):
            if g in AMB:
                x = sub[(wi, gi)]
                s += '' if x == 'N' else alpha[key[g + x] - 1]
            else: s += alpha[key[g] - 1]
        out.append(s)
    return best, ' '.join(out)
N = sum(map(len, words))
flat = [g for w in words for g in w]; sh = flat[:]; random.Random(3).shuffle(sh); ctrl = []; i = 0
for w in words: ctrl.append(sh[i:i + len(w)]); i += len(w)
b = max((run(words, s) for s in range(R)), key=lambda x: x[0])
c = max((run(ctrl, s) for s in range(R)), key=lambda x: x[0])
print(f'solve={b[0]/N:.3f} ctrl={c[0]/N:.3f} diff={(b[0]-c[0])/N:.3f}\n{b[1]}')
