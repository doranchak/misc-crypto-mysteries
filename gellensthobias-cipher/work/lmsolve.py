"""Word-boundary-aware n-gram substitution solver (simulated annealing).
Glyph classes map to plaintext letters; mapping need not be injective (homophones allowed).
usage: lmsolve.py corpus.txt transcription.txt [restarts] [iters] [alphabet-mode]"""
import sys, re, math, random, collections, unicodedata
import numpy as np

def load_corpus(path, alpha=None):
    t = open(path, encoding='utf-8', errors='ignore').read().lower()
    # strip combining diacritics (NFD) but keep base letters; keep ς/ł/ø etc. as-is
    t = unicodedata.normalize('NFD', t)
    t = ''.join(ch for ch in t if unicodedata.category(ch) != 'Mn')
    t = unicodedata.normalize('NFC', t)
    if alpha is None:
        cnt = collections.Counter(ch for ch in t if ch.isalpha())
        tot = sum(cnt.values())
        # dominant script only: letters with >=0.1% share
        scr = collections.Counter()
        for ch, c in cnt.items(): scr[unicodedata.name(ch, 'X ?').split()[0]] += c
        main = scr.most_common(1)[0][0]
        alpha = ''.join(sorted(ch for ch, c in cnt.items()
                               if c >= tot * 1e-3 and unicodedata.name(ch, 'X ?').split()[0] == main))
    keep = set(alpha)
    t = ''.join(ch if ch in keep else ' ' for ch in t)
    t = re.sub(r' +', ' ', t).strip()
    return t, alpha

class LM:
    def __init__(self, text, alpha, n=4):
        self.alpha = alpha; self.n = n
        self.V = len(alpha) + 1
        self.idx = {c: i + 1 for i, c in enumerate(alpha)}; self.idx[' '] = 0
        s = np.array([self.idx[c] for c in text], dtype=np.int64)
        V = self.V
        cnt = [None] * (n + 1)
        for k in range(1, n + 1):
            ids = np.zeros(len(s) - k + 1, dtype=np.int64)
            for j in range(k):
                ids = ids * V + s[j:len(s) - k + 1 + j]
            cnt[k] = np.bincount(ids, minlength=V ** k).astype(np.float64).reshape((V,) * k)
        p = (cnt[1] + 1) / (cnt[1].sum() + V)
        for k in range(2, n + 1):
            c = cnt[k]; ctx = c.sum(axis=-1, keepdims=True)
            p = (c + 2 * p[None, ...]) / (ctx + 2)
        self.lp = np.log(p).astype(np.float64)

    def score_ids(self, ids):
        n = self.n; lp = self.lp
        s = [0] * (n - 1) + ids + [0]
        tot = 0.0
        for i in range(n - 1, len(s)):
            tot += lp[tuple(s[i - n + 1:i + 1])]
        return tot

def parse(path):
    words = []
    for line in open(path, encoding='utf-8'):
        if not re.match(r'^[TL]\d', line): continue
        for w in line.split(':', 1)[1].split():
            if w in '|,-': continue
            g = re.findall(r"[A-Za-z(]['_-]*", w)
            if g: words.append(g)
    return words

def solve(lm, words, classes, iters, rnd, T0=3.0, T1=0.05):
    L = len(lm.alpha)
    key = {c: rnd.randrange(L) + 1 for c in classes}
    def sc(key):
        ids = []
        for w in words:
            ids += [key[g] for g in w] + [0]
        return lm.score_ids(ids[:-1])
    cur = sc(key); best = cur; bkey = dict(key)
    cl = list(classes)
    for it in range(iters):
        T = T0 * (T1 / T0) ** (it / iters)
        c = rnd.choice(cl); old = key[c]
        if rnd.random() < 0.5:
            key[c] = rnd.randrange(L) + 1
        else:  # swap with another class
            d = rnd.choice(cl); key[c], key[d] = key[d], key[c]
        new = sc(key)
        if new >= cur or rnd.random() < math.exp((new - cur) / T):
            cur = new
            if cur > best: best = cur; bkey = dict(key)
        else:
            if 'd' in locals() and key[c] != old and key.get(d) == old:
                key[c], key[d] = key[d], key[c]
            else:
                key[c] = old
        d = None
    return best, bkey

if __name__ == '__main__':
    corpus, tx = sys.argv[1], sys.argv[2]
    R = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    I = int(sys.argv[4]) if len(sys.argv) > 4 else 20000
    mode = sys.argv[5] if len(sys.argv) > 5 else 'full'   # 'full' = glyph incl. marks, 'base' = strip marks
    text, alpha = load_corpus(corpus)
    print('alphabet', alpha, len(alpha))
    lm = LM(text[:3_000_000], alpha)
    words = parse(tx)
    if mode == 'base':
        words = [[g[0] for g in w] for w in words]
    classes = sorted({g for w in words for g in w})
    nglyph = sum(len(w) for w in words)
    res = []
    for r in range(R):
        rnd = random.Random(r)
        b, k = solve(lm, words, classes, I, rnd)
        res.append((b, k))
        pt = ' '.join(''.join(lm.alpha[k[g] - 1] for g in w) for w in words)
        print(f'restart {r}: {b:.1f} ({b/nglyph:.3f}/glyph)\n  {pt}')
    b, k = max(res, key=lambda x: x[0])
    print('BEST', b, {c: lm.alpha[v - 1] for c, v in sorted(k.items())})
