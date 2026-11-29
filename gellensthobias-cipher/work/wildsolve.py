"""Dictionary 'crossword' solver: reliable glyph classes get an injective letter key; ambiguous
classes (WILD) match 0 or 1 arbitrary letter. Score = sum of best dictionary log-frequency per word.
usage: wildsolve.py transcription wordlist WILDCLASSES [restarts] [iters] [pins]"""
import sys, re, math, random, collections
import numpy as np
tx, wl, wild = sys.argv[1], sys.argv[2], set(sys.argv[3])
R = int(sys.argv[4]) if len(sys.argv) > 4 else 8
I = int(sys.argv[5]) if len(sys.argv) > 5 else 40000
pins = dict(p.split('=') for p in sys.argv[6].split(',')) if len(sys.argv) > 6 and sys.argv[6] else {}
# dictionary
freq = {}
for line in open(wl):
    w, c = line.split()
    w = w.lower()
    if not w.isalpha(): continue
    if len(w) == 1 and w not in ('a', 'i'): continue
    freq[w] = freq.get(w, 0) + int(c)
    if len(freq) >= 30000: break
tot = sum(freq.values())
LP = {w: math.log(c / tot) for w, c in freq.items()}
bylen = collections.defaultdict(list)
for w in LP: bylen[len(w)].append(w)
# cipher words
words = []
for line in open(tx):
    if not re.match(r'^[TL]\d', line): continue
    for w in line.split(':', 1)[1].split():
        if w in '|,-': continue
        g = [x[0] for x in re.findall(r"[A-Za-z(]['_-]*", w)]
        if g: words.append(g)
classes = sorted({g for w in words for g in w if g not in wild})
cidx = {c: i for i, c in enumerate(classes)}
A = 'abcdefghijklmnopqrstuvwxyz'
PEN = -18.0
wdata = []
for w in words:
    rel = [g for g in w if g not in wild]
    nw = len(w) - len(rel)
    # regex
    seen = {}; parts = []
    for g in w:
        if g in wild: parts.append('.?')
        elif g in seen: parts.append(f'(?P={seen[g]})')
        else:
            nm = f'g{len(seen)}'; seen[g] = nm; parts.append(f'(?P<{nm}>.)')
    rx = re.compile('^' + ''.join(parts) + '$')
    uniq = list(seen.keys())
    cands = []
    for L in range(len(rel), len(w) + 1):
        for dw in bylen.get(L, []):
            m = rx.match(dw)
            if not m: continue
            letters = [m.group(seen[g]) for g in uniq]
            if len(set(letters)) != len(letters): continue
            cands.append(([cidx[g] for g in uniq], [A.index(ch) for ch in letters], LP[dw], dw))
    if cands:
        cl = np.array([c[0] for c in cands]); lt = np.array([c[1] for c in cands]); lp = np.array([c[2] for c in cands])
    else:
        cl = lt = lp = None
    wdata.append((w, uniq, cl, lt, lp, [c[3] for c in cands]))
print('words', len(words), 'classes', classes, 'cands', [0 if d[2] is None else len(d[2]) for d in wdata])
inword = collections.defaultdict(list)
for i, d in enumerate(wdata):
    for g in d[1]: inword[cidx[g]].append(i)
def wscore(i, key):
    w, uniq, cl, lt, lp, dws = wdata[i]
    if cl is None or len(uniq) == 0:
        return (PEN if cl is None else float(lp.max())), None
    ok = (key[cl] == lt).all(axis=1)
    if not ok.any(): return PEN * max(1, len(uniq)) ** 0.5, None
    j = int(np.argmax(np.where(ok, lp, -1e9)))
    return float(lp[j]), dws[j]
def solve(seed):
    rnd = random.Random(seed)
    letters = list(range(26)); rnd.shuffle(letters)
    key = np.array(letters[:len(classes)])
    for c, l in pins.items(): 
        j = cidx[c]; li = A.index(l); k = int(np.where(key == li)[0][0]) if li in key else None
        if k is not None: key[k] = key[j]
        key[j] = li
    fixed = {cidx[c] for c in pins}
    ws = [wscore(i, key)[0] for i in range(len(wdata))]
    cur = sum(ws); best = cur; bkey = key.copy()
    free = [i for i in range(len(classes)) if i not in fixed]
    for it in range(I):
        T = 4.0 * (0.05 / 4.0) ** (it / I)
        a = rnd.choice(free)
        old = key.copy()
        if rnd.random() < 0.5:
            b = rnd.choice(free); key[a], key[b] = key[b], key[a]; touched = set(inword[a]) | set(inword[b])
        else:
            l = rnd.randrange(26)
            k = np.where(key == l)[0]
            if len(k): 
                if k[0] in fixed: continue
                key[k[0]] = key[a]; touched = set(inword[a]) | set(inword[int(k[0])])
            else: touched = set(inword[a])
            key[a] = l
        new = cur
        nws = {}
        for i in touched:
            s = wscore(i, key)[0]; nws[i] = s; new += s - ws[i]
        if new >= cur or rnd.random() < math.exp((new - cur) / T):
            cur = new
            for i, s in nws.items(): ws[i] = s
            if cur > best: best = cur; bkey = key.copy()
        else:
            key[:] = old
    return best, bkey
res = []
for r in range(R):
    b, k = solve(r)
    out = []
    for i in range(len(wdata)):
        s, dw = wscore(i, k)
        out.append(dw if dw else '[' + ''.join(A[k[cidx[g]]] if g not in wild else '_' for g in wdata[i][0]) + ']')
    print(f'[{r}] {b:.1f}', ' '.join(out), flush=True)
    res.append((b, k))
b, k = max(res, key=lambda x: x[0])
print('BEST', round(b, 1), {c: A[k[cidx[c]]] for c in classes})
