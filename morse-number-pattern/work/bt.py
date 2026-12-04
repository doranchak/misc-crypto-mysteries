import sys, math
sys.path.insert(0, '/Users/doranchak/projects/github/misc-crypto-mysteries/morse-number-pattern/work')
from data import NUMBERS
from collections import defaultdict
t = NUMBERS.split()
SPACE = {0: '24', 1: '14', 2: '440'}
TOPN = int(sys.argv[2]) if len(sys.argv) > 2 else 20000
freq = {}
for n, line in enumerate(open('/Users/doranchak/projects/github/misc-crypto-mysteries/malbolge-cipher/work/words60k.txt')):
    if n >= TOPN: break
    w, c = line.split()
    if w.isalpha(): freq[w.lower()] = int(c)
freq['a'] = freq.get('a', 1); freq['i'] = freq.get('i', 1)
for one in list(freq):
    if len(one) == 1 and one not in 'ai': del freq[one]
def pat(seq):
    m = {}; return tuple(m.setdefault(s, len(m)) for s in seq)
bypat = defaultdict(list)
for w in freq: bypat[pat(w)].append(w)
tot = sum(freq.values())
def solve(d2):
    D = [0, 10, d2]
    words, cur = [], []
    for i, x in enumerate(t):
        if x == SPACE[i % 3]: words.append(cur); cur = []
        elif len(x) == 3: cur.append('#' + x)
        else: cur.append((int(x) + D[i % 3]) % 100)
    words.append(cur)
    # split punctuation: '#435' at end of word -> drop; '#448' apostrophe -> split
    W = []
    for w in words:
        if '#448' in w:
            k = w.index('#448'); W.append(('A', w[:k])); W.append(('S', w[k+1:]))
        else:
            W.append(('W', [s for s in w if not str(s).startswith('#')]))
    order = sorted(range(len(W)), key=lambda i: -len(W[i][1]))
    best = []
    def cands(kind, cw):
        if kind == 'S': return ['s', 't', 'd', 'm', 'll', 've', 're']
        return bypat.get(pat(cw), [])
    def rec(k, m, inv, score):
        if k == len(order):
            best.append((score, dict(m))); return
        kind, cw = W[order[k]]
        for w in cands(kind, cw):
            if len(w) != len(cw): continue
            ok = True; added = []
            for s, ch in zip(cw, w):
                if s in m:
                    if m[s] != ch: ok = False; break
                elif ch in inv:
                    ok = False; break
                else:
                    m[s] = ch; inv[ch] = s; added.append(s)
            if ok:
                sc = score + math.log(freq.get(w, tot*1e-7) / tot)
                rec(k + 1, m, inv, sc)
            for s in added: del inv[m[s]]; del m[s]
            if len(best) > 200000: return
    rec(0, {}, {}, 0.0)
    best.sort(key=lambda x: -x[0])
    out = []
    for sc, m in best[:15]:
        txt = ' '.join(''.join(m.get(s, '?') if not str(s).startswith('#') else {'#435': ',', '#448': "'"}[s] for s in w) for w in words)
        out.append((round(sc, 1), txt))
    return len(best), out
for d2 in [int(x) for x in sys.argv[1].split(',')]:
    n, out = solve(d2)
    print('d2', d2, 'solutions', n)
    for o in out: print('  ', o)
