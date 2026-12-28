"""Compare the cipher letters with what common cipher families produce from English.
English sample: Venus in Furs (Gutenberg #6852, public domain) given as argv[1].
Usage: python3.11 -I work/baseline.py <venus.txt> -> results/baseline.json
Features: IoC, doubled letters per 100 bigrams, P(vowel|vowel), P(vowel|consonant), % of J/Q/X/Z.
"""
import sys, json, random, re, collections, statistics
random.seed(1)
S = json.load(open('results/segments.json'))
pages = [S[p]['letters'] for p in sorted(S) if len(S[p]['letters']) > 50]
eng = re.sub(r'[^A-Z]', '', open(sys.argv[1], encoding='utf-8').read().upper())
eng = eng[2000:-20000]
A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'; V = set('AEIOU')
def feats(texts):
    n = sum(len(t) for t in texts)
    c = collections.Counter(''.join(texts))
    ioc = sum(v*(v-1) for v in c.values())/(n*(n-1))
    big = [(a, b) for t in texts for a, b in zip(t, t[1:])]
    dbl = 100*sum(a == b for a, b in big)/len(big)
    vv = sum(a in V and b in V for a, b in big); vx = sum(a in V for a, b in big)
    cv = sum(a not in V and b in V for a, b in big); cx = sum(a not in V for a, b in big)
    jqxz = 100*sum(c[x] for x in 'JQXZ')/n
    return dict(ioc=round(ioc, 4), dbl=round(dbl, 2), pvv=round(vv/vx, 3), pvc=round(cv/cx, 3), jqxz=round(jqxz, 2))
def sample_eng():
    out = []
    for t in pages:
        i = random.randrange(len(eng)-len(t)); out.append(eng[i:i+len(t)])
    return out
def mono(t, k): return t.translate(str.maketrans(A, k))
def vig(t, key): return ''.join(A[(A.index(ch)+key[i % len(key)]) % 26] for i, ch in enumerate(t))
def columnar(t, w):
    order = list(range(w)); random.shuffle(order)
    return ''.join(t[c::w] for c in order)
VOW = 'AEIOU'; CON = [x for x in A if x not in VOW]
def classshift(t):
    out = []
    for ch in t:
        if ch in VOW: out.append(VOW[(VOW.index(ch)+random.randrange(5)) % 5])
        else: out.append(CON[(CON.index(ch)+random.randrange(21)) % 21])
    return ''.join(out)
obsfreq = collections.Counter(''.join(pages))
pool = ''.join(k*v for k, v in obsfreq.items())
models = {
 'English plaintext (Venus in Furs)': lambda: sample_eng(),
 'simple substitution of English (one key)': lambda: (lambda k: [mono(t, k) for t in sample_eng()])(''.join(random.sample(A, 26))),
 'columnar transposition of English (width 5-15)': lambda: [columnar(t, random.randint(5, 15)) for t in sample_eng()],
 'Vigenere, random key length 5': lambda: [vig(t, [random.randrange(26) for _ in range(5)]) for t in sample_eng()],
 'Gronsfeld key 1975': lambda: [vig(t, [1, 9, 7, 5]) for t in sample_eng()],
 'vowel->vowel / consonant->consonant random shifts': lambda: [classshift(t) for t in sample_eng()],
 'random letters, uniform': lambda: [''.join(random.choice(A) for _ in t) for t in pages],
 'random letters, observed frequencies': lambda: [''.join(random.choice(pool) for _ in t) for t in pages],
}
res = {'observed (A Few Drawings, 13 letter pages, %d letters)' % sum(map(len, pages)): feats(pages)}
for name, f in models.items():
    runs = [feats(f()) for _ in range(30)]
    res[name] = {k: round(statistics.mean(r[k] for r in runs), 4) for k in runs[0]}
    res[name]['sd_dbl'] = round(statistics.pstdev(r['dbl'] for r in runs), 2)
for k, v in res.items():
    print(f'{k:55s}', v)
json.dump(res, open('results/baseline.json', 'w'), indent=1)
