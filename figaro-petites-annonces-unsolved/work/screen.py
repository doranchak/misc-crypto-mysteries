"""screen.py: try every known Figaro system table + generic shifts on every transcribed undeciphered notice.
usage: python3 work/screen.py [min_cov]   -> results/screen.tsv (best transforms per notice) and prints hits.
Coverage = share of cipher-word letters (words not in the lexicon, or containing digits) that become lexicon words."""
import json, re, sys, glob, unicodedata, collections, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
MINCOV = float(sys.argv[1]) if __name__ == '__main__' and len(sys.argv) > 1 else 0.6
LEX = {}
for line in open('data/lexicon_fr.tsv'):
    w, b, f = line.rstrip('\n').split('\t'); b = int(b); f = int(f)
    if f >= 1 or b >= 3: LEX[w] = (b, f)
for line in open('data/lexicon_en.tsv'):
    w, c = line.rstrip('\n').split('\t'); c = int(c)
    if c >= 5 and len(w) >= 3 and w not in LEX: LEX[w] = (c, 0)
def good(w):
    if len(w) == 1: return w in 'aeyjmtlcdnsv'
    return w in LEX
def deacc(t):
    t = t.replace('œ', 'oe').replace('Œ', 'OE')
    t = unicodedata.normalize('NFKD', t); return ''.join(c for c in t if not unicodedata.combining(c))
def load_trans():
    rows = {}
    for f in sorted(glob.glob('data/transcriptions/part_*.tsv')):
        for line in open(f):
            p = line.rstrip('\n').split('\t')
            if len(p) < 4 or not p[0].isdigit(): continue
            rows[int(p[0])] = dict(idx=int(p[0]), date=p[1], sig=p[2], text=p[3], notes=p[4] if len(p) > 4 else '')
    return rows
def clean(text):
    t = re.sub(r'-\s*/\s*', '', text); t = t.replace(' / ', ' ')
    t = re.sub(r'\{([^|}]*)\|[^}]*\}', r'\1', t)
    return deacc(t)
def words(t):
    return re.findall(r"[A-Za-z0-9¿]+", t)
AL26 = 'abcdefghijklmnopqrstuvwxyz'; AL25 = 'abcdefghijklmnopqrstuvxyz'
def caesar(k, al):
    return {c: al[(i - k) % len(al)] for i, c in enumerate(al)}
def atbash(k, al):
    return {c: al[(k - i) % len(al)] for i, c in enumerate(al)}
def transforms():
    T = []
    for al, nm in ((AL26, '26'), (AL25, '25')):
        for k in range(1, len(al)):
            T.append((f'caesar{nm}-{k}', caesar(k, al), False))
        for k in range(len(al)):
            T.append((f'atbash{nm}+{k}', atbash(k, al), False))
    T.append(('reverse', {}, True))
    import itertools
    CONS = 'bcdfghjklmnpqrstvwxz'
    for perm in itertools.permutations('aeiou'):
        for k in range(-3, 4):
            m = {str(i + 1): v for i, v in enumerate(perm)}
            for i, c in enumerate(CONS): m[c] = CONS[(i - k) % len(CONS)]
            for v in 'aeiouy': m[v] = v
            T.append((f'digvow{"".join(perm)}+cons{k}', m, False))
    for al, nm in ((AL26, '26'),):
        for k in range(1, 26):
            T.append((f'rev+caesar{nm}-{k}', caesar(k, al), True))
    lib = json.load(open('data/table_library.json'))
    for i, t in enumerate(lib):
        ks = [c for c, p in t['pairs']]
        if all(len(c) == 1 for c in ks):
            m = {c.lower(): p.lower() for c, p in t['pairs'] if p and len(p) >= 1}
            m = {c: (p.split('/')[0] if '/' in p else p) for c, p in m.items()}
            m = {c: ('' if p in ('nulle', 'null') else p) for c, p in m.items()}
            sig = ','.join(list(t['sigs'])[:3])
            T.append((f'table#{i}[{sig}|{t["first"][:4]}]', m, False))
            T.append((f'table#{i}rev[{sig}|{t["first"][:4]}]', m, True))
            inv = {}
            for c, p in t['pairs']:
                p = p.lower().split('/')[0]
                if len(p) == 1 and p.isalpha() and p not in inv: inv[p] = c.lower()
            if len(inv) >= 10:
                T.append((f'table#{i}inv[{sig}|{t["first"][:4]}]', inv, False))
    return T
def numtables():
    lib = json.load(open('data/table_library.json')); out = []
    for i, t in enumerate(lib):
        ks = [c for c, p in t['pairs']]
        if all(c.isdigit() for c in ks) and any(len(c) > 1 for c in ks):
            m = {int(c): (p.split('/')[0] if p else '?') for c, p in t['pairs']}
            out.append((f'numtable#{i}[{",".join(list(t["sigs"])[:3])}|{t["first"][:4]}]', m))
    for k in range(0, 4):
        out.append((f'A1Z26-{k}', {n: AL26[(n - 1 - k) % 26] for n in range(0, 100)}))
        out.append((f'Z1A26-{k}', {n: AL26[(26 - n + k) % 26] for n in range(0, 100)}))
        out.append((f'A1Z25-{k}', {n: AL25[(n - 1 - k) % 25] for n in range(0, 100)}))
    return out
from array import array
LM = array('f'); LM.frombytes(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fr_fig_nosp.bin'), 'rb').read())
def lmscore(txt):
    x = [ord(c) - 97 for c in txt if 'a' <= c <= 'z']
    if len(x) < 4: return -9.0
    a = b = c = 26; s = 0.0
    for d in x:
        s += LM[((a*27+b)*27+c)*27+d]; a, b, c = b, c, d
    return s / len(x)
def main():
    rows = load_trans(); T = transforms(); NT = numtables()
    out = open('results/screen.tsv', 'w'); hits = []
    for idx in sorted(rows):
        r = rows[idx]; t = clean(r['text'])
        ws = [w.lower() for w in words(t)]
        cw = [w for w in ws if len(w) >= 2 and (re.search(r'\d', w) and re.search(r'[a-z]', w) or (w.isalpha() and not good(w)))]
        # dotted number groups (e.g. 1.0.4.7 or 12-5-3)
        ngroups = [list(map(int, re.split(r'[.,-]', g))) for g in re.findall(r'\d+(?:[.,-]\d+)+', t)]
        best = []
        L = sum(len(w) for w in cw)
        if len(cw) >= 1 and L >= 5:
            for name, m, rev in T:
                tot = 0; cov = 0; dec = []
                for w in cw:
                    x = w[::-1] if rev else w
                    p = ''.join(m.get(c, c) for c in x)
                    dec.append(p)
                    if p.isalpha() and good(p): cov += len(w)
                best.append((cov / L + 0.5 * max(0, lmscore(''.join(dec)) + 2.6), name, ' '.join(dec)))
        if ngroups and sum(len(g) for g in ngroups) >= 6:
            Lg = sum(len(g) for g in ngroups)
            for name, m in NT:
                cov = 0; dec = []
                for g in ngroups:
                    p = ''.join(m.get(n, '?') for n in g); dec.append(p)
                    if good(p): cov += len(g)
                best.append((cov / Lg + 0.5 * max(0, lmscore(''.join(dec)) + 2.6), name, ' '.join(dec)))
        best.sort(key=lambda x: -x[0])
        top = best[:3]
        for c, n, d in top:
            out.write(f"{idx}\t{r['date']}\t{r['sig']}\t{c:.2f}\t{n}\t{d[:200]}\n")
        if top and top[0][0] >= MINCOV:
            hits.append((idx, r['date'], r['sig'], top[0]))
    out.close()
    for h in hits:
        print(h[0], h[1], h[2], f'{h[3][0]:.2f}', h[3][1], '|', h[3][2][:150])
    print(len(hits), 'hits of', len(rows))
if __name__ == '__main__':
    main()
