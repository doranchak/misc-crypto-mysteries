"""Word-pattern CSP with corrected segmentation (printed '.' inside words read as ',').
Words: 7 15 7 | 9 2 1 8 2 17 10 9 4 | 9 13 17 8 6 | 4 5 5 9 2 13 7 5 9 2 17 9 | 17 10 4 13 17 9
For each language list: candidates per word (injective pattern), and all consistent full assignments."""
import sys, os, re, unicodedata, itertools
CD = sys.argv[1]
WORDS = [[7,15,7],[9,2,1,8,2,17,10,9,4],[9,13,17,8,6],[4,5,5,9,2,13,7,5,9,2,17,9],[17,10,4,13,17,9]]
def norm(t):
    t = t.replace('œ','oe').replace('æ','ae').replace('ß','ss')
    t = unicodedata.normalize('NFKD', t)
    return ''.join(c for c in t if not unicodedata.combining(c)).lower()
def load(lang, minc=2):
    L = {}
    for line in open(os.path.join(CD, f'{lang}_50k.txt'), encoding='utf-8'):
        w, n = line.split(); w = norm(w)
        if re.fullmatch(r'[a-z]+', w) and int(n) >= minc: L[w] = L.get(w, 0) + int(n)
    return L
def pat(s):
    m = {}; return tuple(m.setdefault(x, len(m)) for x in s)
def merge(m, seq, w):
    m = dict(m)
    for x, ch in zip(seq, w):
        if m.setdefault(x, ch) != ch: return None
    if len(set(m.values())) != len(m): return None
    return m
for lang in ['pt', 'it', 'es', 'fr', 'en', 'de', 'nl']:
    lex = load(lang)
    cands = [[w for w in lex if len(w) == len(s) and pat(w) == pat(s)] for s in WORDS]
    # order: most constrained first (long words)
    order = sorted(range(len(WORDS)), key=lambda i: len(cands[i]))
    sols = []
    def rec(k, m, chosen):
        if k == len(order):
            sols.append(dict(chosen)); return
        i = order[k]
        for w in cands[i]:
            m2 = merge(m, WORDS[i], w)
            if m2 is not None:
                chosen[i] = w; rec(k+1, m2, chosen); del chosen[i]
    rec(0, {}, {})
    print(lang, 'cands/word', [len(c) for c in cands], 'full solutions', len(sols))
    for s in sols[:10]: print('   ', ' '.join(s[i] for i in range(len(WORDS))))
