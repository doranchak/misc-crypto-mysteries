"""For each language word list, count consistent (C,G) and (C,G,A) full-word assignments,
injective and non-injective, forward and reversed words. Prints counts and a few examples."""
import sys, os, re, unicodedata, collections
CD = sys.argv[1]
WORDS = {'A': [7,15,7], 'C': [2,1,8,2,17,10,9,4], 'G': [17,10,4,13,17,9]}
def norm(t):
    t = t.replace('œ','oe').replace('æ','ae').replace('ß','ss')
    t = unicodedata.normalize('NFKD', t)
    return ''.join(c for c in t if not unicodedata.combining(c)).lower()
def load(lang, minc=5):
    L = []
    for line in open(os.path.join(CD, f'{lang}_50k.txt'), encoding='utf-8'):
        w, n = line.split()
        w = norm(w)
        if re.fullmatch(r'[a-z]+', w) and int(n) >= minc: L.append(w)
    return set(L)
def merge(m, seq, w, inj):
    m = dict(m)
    for x, ch in zip(seq, w):
        if m.setdefault(x, ch) != ch: return None
    if inj and len(set(m.values())) != len(m): return None
    return m
for lang in ['fr', 'en', 'de', 'it', 'es', 'nl', 'pt']:
    lex = load(lang)
    for rev in (False, True):
        seqs = {k: (v[::-1] if rev else v) for k, v in WORDS.items()}
        for inj in (True, False):
            cand = {k: [w for w in lex if len(w) == len(s) and merge({}, s, w, inj)] for k, s in seqs.items()}
            cg = []
            for wc in cand['C']:
                m1 = merge({}, seqs['C'], wc, inj)
                for wg in cand['G']:
                    m2 = merge(m1, seqs['G'], wg, inj)
                    if m2:
                        acount = [wa for wa in cand['A'] if merge(m2, seqs['A'], wa, inj)]
                        cg.append((wc, wg, len(acount), acount[:3]))
            print(lang, 'rev' if rev else 'fwd', 'inj' if inj else 'hom', 'C', len(cand['C']), 'G', len(cand['G']), 'CG', len(cg), 'CGA', sum(1 for x in cg if x[2]), cg[:4])
