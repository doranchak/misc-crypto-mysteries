"""T6: likelihood of the last 18 symbols under competing generative models (forward algorithm),
calibrated on simulated data.
  English(eps)  : English continuation of the plaintext (letter 4-gram LM, context = preceding plaintext),
                  homophone picked uniformly (part-3 behaviour), each symbol a slip with prob eps.
  Random filler : symbols iid with Z408 body frequencies.
  Copy (free)   : runs copied from anywhere in the body (HMM over source positions).
  Copy (column) : runs copied from the SAME COLUMN of earlier rows (sheet-aligned copying).
Copy models average the likelihood over a grid of run-continuation rho and copy-share pi."""
import sys, os, json, random, re, collections, math
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
import charlm
P4 = charlm.load()
SY = SYMS; SI = {s: i for i, s in enumerate(SY)}; NSY = len(SY)
H = np.zeros((26, NSY))          # P(symbol | letter) under uniform homophone choice
for s in SY: H[ord(KEY[s]) - 65, SI[s]] = 1.0
hsum = H.sum(axis=1, keepdims=True); H = np.divide(H, hsum, out=np.zeros_like(H), where=hsum > 0)
cnt = collections.Counter(BODY_C); FREQ = np.array([(cnt[s] + 1) / (len(BODY_C) + NSY) for s in SY])
BODY_I = np.array([SI[s] for s in BODY_C])
def ll_english(sym, ctx, eps):
    """log10 P(symbols | English continuation of ctx (>=3 letters), slip prob eps)"""
    a = np.zeros((26, 26, 26)); c = [ord(x) - 65 for x in ctx[-3:]]; a[c[0], c[1], c[2]] = 1.0
    tot = 0.0
    for s in sym:
        O = (1 - eps) * H[:, SI[s]] + eps / NSY
        a = np.einsum('xyz,xyzw->yzw', a, P4) * O[None, None, :]
        z = a.sum(); tot += math.log10(z); a /= z
    return tot
def ll_random(sym):
    return sum(math.log10(FREQ[SI[s]]) for s in sym)
RHOS = (0.3, 0.5, 0.7, 0.85); PIS = (0.25, 0.5, 0.75, 0.9); DELTA = 0.02
def ll_copy(sym, start=N_BODY, column=False, rhos=RHOS, pis=PIS):
    n = len(sym); obs = np.array([SI[s] for s in sym])
    allowed = []
    for t in range(n):
        if column: m = (np.arange(N_BODY) % 17) == ((start + t) % 17)
        else: m = np.ones(N_BODY, bool)
        allowed.append(m / m.sum())
    em = [(1 - DELTA) * (BODY_I == obs[t]) + DELTA / NSY for t in range(n)]
    liks = []
    for rho in rhos:
        for pi in pis:
            a = pi * allowed[0] * em[0]; r = (1 - pi) * FREQ[obs[0]]
            z = a.sum() + r; lt = math.log10(z); a /= z; r /= z
            for t in range(1, n):
                newseg = a.sum() * (1 - rho) + r
                cont = np.zeros(N_BODY); cont[1:] = a[:-1] * rho
                a = (cont + newseg * pi * allowed[t]) * em[t]
                r = newseg * (1 - pi) * FREQ[obs[t]]
                z = a.sum() + r; lt += math.log10(z); a /= z; r /= z
            liks.append(lt)
    m = max(liks)
    return m + math.log10(sum(10 ** (l - m) for l in liks) / len(liks))
def ll_copy_fixed(sym, start, column, rho, pi):
    return ll_copy(sym, start, column, (rho,), (pi,))
MODELS = ['English, no slips', 'English, 2% slips', 'English, 5% slips', 'Random filler', 'Copy (free)', 'Copy (same column)']
def all_ll(sym, ctx, start=N_BODY):
    return [ll_english(sym, ctx, 1e-9), ll_english(sym, ctx, 0.02), ll_english(sym, ctx, 0.05), ll_random(sym),
            ll_copy(sym, start, False), ll_copy(sym, start, True)]
def main():
    global letters
    # ---- simulations
    random.seed(408); np.random.seed(408)
    letters = re.sub('[^A-Z]', '', open(os.path.join(HERE, '..', '..', 'zodiac-z32-cipher', 'data', 'zodiac-letters-combined.txt')).read().upper())
    grams = {BODY_P[i:i+12] for i in range(len(BODY_P) - 11)} | {LASTP[:12], LASTP[6:]}
    mask = [True] * len(letters)
    for i in range(len(letters) - 11):
        if letters[i:i+12] in grams:
            for k in range(i, i + 12): mask[k] = False
    letters = ''.join(c if k else '#' for c, k in zip(letters, mask))
    def sim_genuine(eps=0.02):
        while True:
            j = random.randrange(3, len(letters) - 18)
            ctx, pt = letters[j-3:j], letters[j:j+18]
            if '#' not in ctx + pt and all(ch in HOMS for ch in pt): break
        sym = [random.choice(HOMS[ch]) if random.random() >= eps else random.choice(SY) for ch in pt]
        return ''.join(sym), ctx
    def sim_copy(column, rho=0.6, pi=0.6):
        out = []; j = None
        for t in range(18):
            if j is not None and random.random() < rho and j + 1 < N_BODY:
                j += 1
            else:
                if random.random() < pi:
                    if column: j = random.choice([q for q in range(N_BODY) if q % 17 == (N_BODY + t) % 17])
                    else: j = random.randrange(N_BODY)
                else: j = None
            if j is None: out.append(random.choices(SY, FREQ)[0])
            else: out.append(BODY_C[j] if random.random() >= DELTA else random.choice(SY))
        return ''.join(out)
    def sim_random():
        return ''.join(random.choices(SY, FREQ, k=18))
    NS = int(os.environ.get("NS", 300))
    sims = {'genuine English (2% slips)': [sim_genuine() for _ in range(NS)],
            'random filler': [(sim_random(), 'IFE') for _ in range(NS)],
            'copied runs (free)': [(sim_copy(False), 'IFE') for _ in range(NS)],
            'copied runs (same column)': [(sim_copy(True), 'IFE') for _ in range(NS)]}
    ctx = BODY_P[-20:]
    tgt = all_ll(LAST, ctx)
    print('target', [round(x, 2) for x in tgt])
    res = {'models': MODELS, 'target': tgt, 'target17': all_ll(LAST[1:], BODY_P[-20:] + 'E', N_BODY + 1), 'sims': {}}
    for name, xs in sims.items():
        L = [all_ll(s, c) for s, c in xs]
        res['sims'][name] = L
        # classification among 4 main hypotheses: E2, random, copy free, copy col
        idx = [1, 3, 4, 5]
        win = collections.Counter(MODELS[max(idx, key=lambda k: l[k])] for l in L)
        print(name, dict(win))
    json.dump(res, open(os.path.join(HERE, 'results', 'bayes.json'), 'w'))
    idx = [1, 3, 4, 5]
    m = max(tgt[k] for k in idx)
    post = {MODELS[k]: 10 ** (tgt[k] - m) for k in idx}; z = sum(post.values())
    print('target posterior (equal priors):', {k: round(v / z, 4) for k, v in post.items()})


if __name__ == '__main__':
    main()
