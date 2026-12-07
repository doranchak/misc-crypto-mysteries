"""Word-aware simple-substitution solver for the Abyss transcription.

Score = sum over cipher words of log( lam*P_dict(w) + (1-lam)*P_char(w) ),
P_dict from a frequency list (OpenSubtitles 50k, hermitdave/FrequencyWords),
P_char from a smoothed letter-trigram model trained on the same list (token weighted).
Mapping: each glyph class -> one plaintext letter; two classes may share a letter
(handwriting variants), at a small penalty per shared letter.

usage: python solve.py LANG [merge-spec] [--null N] [--restarts R]
  merge-spec e.g. "Z=2,H=4,x=:,`='"  (merge glyph classes before solving)
"""
import sys, math, random, collections, re, os

DL = '/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/3c784118-1f3f-4c2e-87b5-3c0357ce3763/scratchpad/dl'
ALPH = {
    'ru': 'абвгдежзийклмнопрстуфхцчшщъыьэюя',
    'uk': "абвгґдеєжзиіїйклмнопрстуфхцчшщьюя",
    'de': 'abcdefghijklmnopqrstuvwxyzäöüß',
    'en': 'abcdefghijklmnopqrstuvwxyz',
}

def load_lm(lang, topn=50000):
    alph = ALPH[lang]
    words = collections.Counter()
    for line in open(f'{DL}/{lang}_50k.txt', encoding='utf-8'):
        p = line.split()
        if len(p) != 2: continue
        w, c = p[0].lower(), int(p[1])
        if lang == 'ru': w = w.replace('ё', 'е')
        if lang == 'uk': w = w.replace("'", '').replace('’', '')
        if not w or any(ch not in alph for ch in w): continue
        words[w] += c
    tot = sum(words.values())
    pdict = {w: c / tot for w, c in words.items()}
    # trigram char model, token weighted (sqrt to soften the top words)
    tri = collections.Counter(); bi = collections.Counter()
    for w, c in words.items():
        wt = math.sqrt(c)
        s = '^^' + w + '$'
        for i in range(2, len(s)):
            tri[s[i-2:i+1]] += wt; bi[s[i-2:i]] += wt
    V = len(alph) + 1
    def pchar(w):
        s = '^^' + w + '$'; lp = 0.0
        for i in range(2, len(s)):
            lp += math.log((tri[s[i-2:i+1]] + 0.1) / (bi[s[i-2:i]] + 0.1 * V))
        return lp
    return alph, pdict, pchar

def load_text(path, merges):
    words = []
    for line in open(path, encoding='utf-8'):
        if line.startswith('#') or not line.strip(): continue
        if os.environ.get('SKIP') and line.split()[0] in os.environ['SKIP'].split(','): continue
        for tok in line.split()[1:]:
            tok = tok.strip('.,:')
            if tok: words.append(tok)
    if merges:
        for a, b in merges.items():
            words = [w.replace(a, b) for w in words]
    return words

class Scorer:
    def __init__(self, lang, lam=0.85):
        self.alph, self.pdict, self.pchar = load_lm(lang)
        self.lam = lam; self.cache = {}
    def word(self, w):
        v = self.cache.get(w)
        if v is None:
            pd = self.pdict.get(w, 0.0)
            v = math.log(self.lam * pd + (1 - self.lam) * math.exp(self.pchar(w)))
            self.cache[w] = v
        return v

def total(words, key, sc, share_pen=4.0):
    s = 0.0
    for w in words:
        s += sc.word(''.join(key[c] for c in w))
    vals = list(key.values())
    s -= share_pen * (len(vals) - len(set(vals)))
    return s

def anneal(words, sc, iters=60000, T0=6.0, seed=None, share_pen=None):
    import os
    if share_pen is None: share_pen = float(os.environ.get('PEN', '10'))
    rnd = random.Random(seed)
    syms = sorted({c for w in words for c in w})
    alph = sc.alph
    occ = {c: [i for i, w in enumerate(words) if c in w] for c in syms}
    key = {c: rnd.choice(alph) for c in syms}
    ws = [sc.word(''.join(key[c] for c in w)) for w in words]
    def shared(): 
        v = list(key.values()); return share_pen * (len(v) - len(set(v)))
    cur = sum(ws) - shared(); best = (cur, dict(key))
    for it in range(iters):
        T = T0 * (1 - it / iters) + 0.05
        c = rnd.choice(syms)
        if rnd.random() < 0.5:
            d = None; old = key[c]; key[c] = rnd.choice(alph); aff = occ[c]
        else:
            d = rnd.choice(syms); key[c], key[d] = key[d], key[c]
            aff = sorted(set(occ[c]) | set(occ[d]))
        newv = {i: sc.word(''.join(key[x] for x in words[i])) for i in aff}
        new = cur + sum(newv[i] - ws[i] for i in aff)
        new = new + (cur + shared() - sum(ws)) * 0  # placeholder
        # recompute shared penalty exactly
        new = sum(ws) + sum(newv[i] - ws[i] for i in aff) - shared()
        if new >= cur or rnd.random() < math.exp((new - cur) / T):
            cur = new
            for i in aff: ws[i] = newv[i]
        else:
            if d is None: key[c] = old
            else: key[c], key[d] = key[d], key[c]
        if cur > best[0]: best = (cur, dict(key))
    return best

def main():
    lang = sys.argv[1]
    merges = {}
    args = sys.argv[2:]
    nnull = 0; restarts = 8; iters = 60000
    i = 0
    while i < len(args):
        a = args[i]
        if a == '--null': nnull = int(args[i+1]); i += 2; continue
        if a == '--restarts': restarts = int(args[i+1]); i += 2; continue
        if a == '--iters': iters = int(args[i+1]); i += 2; continue
        for part in a.split(','):
            if '=' in part:
                x, y = part.split('=', 1); merges[x] = y
        i += 1
    here = __file__.rsplit('/', 1)[0]
    import os
    words = load_text(f'{here}/' + os.environ.get('TX', 'transcription.txt'), merges)
    sc = Scorer(lang)
    def run(ws, tag):
        res = [anneal(ws, sc, iters=iters, seed=r) for r in range(restarts)]
        res.sort(key=lambda t: -t[0])
        return res
    res = run(words, 'real')
    print(f'== {lang} merges={merges} restarts={restarts} iters={iters}')
    for s, key in res[:3]:
        print(f'{s:.1f}  ' + ' '.join(''.join(key[c] for c in w) for w in words))
        print('     key:', ' '.join(f'{c}={key[c]}' for c in sorted(key)))
    def cov(ws, key, top=20000):
        ranked = sorted(sc.pdict, key=lambda w: -sc.pdict[w])[:top]; S = set(ranked)
        dec = [''.join(key[c] for c in w) for w in ws]
        return sum(1 for d in dec if d in S) / len(dec)
    print(f'  dict coverage (top20k) real: {cov(words, res[0][1]):.2f}')
    if nnull:
        allg = [c for w in words for c in w]
        lens = [len(w) for w in words]
        nulls = []
        for n in range(nnull):
            rnd = random.Random(1000 + n); g = allg[:]; rnd.shuffle(g)
            ws = []; k = 0
            for L in lens: ws.append(''.join(g[k:k+L])); k += L
            r = run(ws, 'null')[0]
            nulls.append(r[0]); print('   cov', round(cov(ws, r[1]),2))
            print(f'  null{n}: {r[0]:.1f}  ' + ' '.join(''.join(r[1][c] for c in w) for w in ws)[:160])
        m = sum(nulls) / len(nulls); sd = (sum((x - m) ** 2 for x in nulls) / max(1, len(nulls) - 1)) ** .5
        print(f'  real best {res[0][0]:.1f} vs null mean {m:.1f} sd {sd:.1f}  z={(res[0][0]-m)/sd if sd else 0:.2f}')

if __name__ == '__main__':
    main()
