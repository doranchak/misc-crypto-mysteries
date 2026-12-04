"""Generic interpolated 1-4 gram char LM over an arbitrary alphabet (+space) and SA substitution solver."""
import numpy as np, math, random, re
CORP = '/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/5f4db87d-3389-451a-8a68-508517edd079/scratchpad/corp/'
ALPH = {
 'ru': 'АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ',
 'uk': 'АБВГҐДЕЄЖЗИІЇЙКЛМНОПРСТУФХЦЧШЩЬЮЯ',
 'en': 'ABCDEFGHIJKLMNOPQRSTUVWXYZ',
}
FILES = {'ru': ['rus_news_2022_30K/rus_news_2022_30K-sentences.txt', 'rus_wikipedia_2021_30K/rus_wikipedia_2021_30K-sentences.txt'],
         'uk': ['ukr_wikipedia_2021_30K/ukr_wikipedia_2021_30K-sentences.txt']}
def corpus(lang):
    if lang == 'en':
        txt = open('/Users/doranchak/projects/github/misc-crypto-mysteries/xqcp-arg-string/work/en_corpus.txt').read()
    else:
        txt = '\n'.join(l.split('\t', 1)[-1] for f in FILES[lang] for l in open(CORP + f, encoding='utf-8'))
    txt = txt.upper().replace('Ё', 'Е') if lang == 'ru' else txt.upper()
    A = set(ALPH[lang])
    return ' '.join(''.join(c if c in A else ' ' for c in txt).split())
class LM:
    def __init__(self, lang, lam=(0.4, 0.3, 0.2, 0.1)):
        self.alpha = ALPH[lang]; V = len(self.alpha) + 1; self.V = V
        idx = {c: i + 1 for i, c in enumerate(self.alpha)}; idx[' '] = 0
        text = corpus(lang)
        s = np.array([idx[c] for c in text], dtype=np.int64)
        def counts(k):
            ids = np.zeros(len(s) - k + 1, dtype=np.int64)
            for j in range(k): ids = ids * V + s[j:len(s) - k + 1 + j]
            return np.bincount(ids, minlength=V ** k).astype(float).reshape((V,) * k)
        c1, c2, c3, c4 = (counts(k) for k in (1, 2, 3, 4))
        p1 = (c1 + 1) / (c1.sum() + V)
        def cond(c):
            d = c.sum(axis=-1, keepdims=True); return np.where(d > 0, c / np.maximum(d, 1), 1.0 / V)
        l4, l3, l2, l1 = lam
        P = l4 * cond(c4) + l3 * cond(c3)[None] + l2 * cond(c2)[None, None] + l1 * p1[None, None, None]
        self.lp = np.log(P).ravel()
    def score_ids(self, ids):
        V = self.V; a = np.concatenate([[0, 0, 0], ids, [0]])
        k = ((a[:-3] * V + a[1:-2]) * V + a[2:-1]) * V + a[3:]
        return float(self.lp[k].sum())
def anneal(lm, seq, iters=20000, seed=0, pins=None):
    rnd = random.Random(seed); L = len(lm.alpha); pins = pins or {}
    seq = np.array(seq); syms = sorted(set(seq[seq > 0].tolist()))
    key = np.zeros(max(syms) + 1, dtype=np.int64)
    free = [s for s in syms if s not in pins]
    pool = [v for v in range(1, L + 1) if v not in pins.values()]; rnd.shuffle(pool)
    for i, s in enumerate(free): key[s] = pool[i % len(pool)]
    for s, v in pins.items(): key[s] = v
    def sc(k): return lm.score_ids(k[seq] * (seq > 0))
    cur = sc(key); best = (cur, key.copy()); T0 = 1.0; T1 = 0.05
    for it in range(iters):
        T = T0 * (T1 / T0) ** (it / iters)
        a = rnd.choice(free); old = key.copy()
        if rnd.random() < 0.5:
            b = rnd.choice(free); key[a], key[b] = key[b], key[a]
        else:
            v = rnd.choice(pool)
            j = [s for s in free if key[s] == v]
            if j: key[j[0]] = key[a]
            key[a] = v
        new = sc(key)
        if new >= cur or rnd.random() < math.exp((new - cur) / T): cur = new
        else: key = old
        if cur > best[0]: best = (cur, key.copy())
    return best
def text(lm, seq, key):
    return ''.join(' ' if s == 0 else lm.alpha[key[s] - 1] for s in seq)
