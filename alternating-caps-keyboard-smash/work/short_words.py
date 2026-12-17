"""List 4-letter dictionary hits (top-10k English / top-10k Spanish) in the simple layers,
plus stride-k readings (k = 2..4) of the lowercased string. Writes results/short_words.txt."""
import os, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
LET = open(os.path.join(ROOT, 'results', 'ciphertext.txt')).read().strip().replace(' ', '')
LOW = LET.lower()
def words(path, nmax):
    ws = []
    for line in open(path, encoding='utf-8', errors='ignore'):
        p = line.split()
        if not p: continue
        w = ''.join(ch for ch in unicodedata.normalize('NFD', p[0].lower()) if not unicodedata.combining(ch))
        if w and all('a' <= ch <= 'z' for ch in w): ws.append(w)
        if len(ws) >= nmax: break
    return ws
EN = set(words(os.path.join(HERE, 'count_1w_top50k.txt'), 10000))
ES = set(words(os.path.join(ROOT, 'src', 'wordlists', 'es_50k.txt'), 10000))
lay = {'all': LOW, 'reversed': LOW[::-1],
       'upper': ''.join(c for c in LET if c.isupper()).lower(),
       'lower': ''.join(c for c in LET if c.islower())}
for k in (2, 3, 4):
    for o in range(k):
        lay[f'stride{k}+{o}'] = LOW[o::k]
out = []
for nm, s in lay.items():
    hits = sorted({(s[i:i+L], 'en' if s[i:i+L] in EN else 'es') for L in range(4, 9) for i in range(len(s)-L+1)
                   if s[i:i+L] in EN or s[i:i+L] in ES})
    out.append(f'{nm:10s} n={len(s):2d}  ' + (', '.join(f'{w}({l})' for w, l in hits) if hits else '-'))
open(os.path.join(ROOT, 'results', 'short_words.txt'), 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
