"""Step 4: transposition / route / decimation families on the 56 letters (spaceless).
Score = mean AZdecrypt 5-gram byte (English, jarlve reddit v1912). Null = the same search on
200 random shuffles of the scroll's own letters. Controls = 56-letter English windows
transposed by a random member of the family."""
import sys, gzip, json, itertools, random, math, time
sys.path.insert(0, '.')
from common import *
import numpy as np

NG = os.path.expanduser('~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams/5-grams_english_jarlve_reddit_v1912.gz')
T5 = np.frombuffer(gzip.open(NG).read(), dtype=np.uint8).astype(np.float32)
N = 56
W26 = np.array([26 ** 4, 26 ** 3, 26 ** 2, 26, 1])

def score_perms(c, idx):
    """c: (56,) letters; idx: (n, 56) positions -> mean 5-gram score of c[idx] rows"""
    P = c[idx]
    g = P[:, :-4] * W26[0] + P[:, 1:-3] * W26[1] + P[:, 2:-2] * W26[2] + P[:, 3:-1] * W26[3] + P[:, 4:]
    return T5[g].mean(axis=1)

def inv(p):
    q = np.empty_like(p); q[p] = np.arange(len(p)); return q

def perms_railfence():
    out, labs = [], []
    for r in range(2, 21):
        cyc = 2 * (r - 1)
        for off in range(cyc):
            rail = [((i + off) % cyc) if ((i + off) % cyc) < r else cyc - ((i + off) % cyc) for i in range(N)]
            order = np.array(sorted(range(N), key=lambda i: (rail[i], i)))   # encryption reads rails
            out.append(order); labs.append(f'rail fence r={r} off={off} (read rails)')
            out.append(inv(order)); labs.append(f'rail fence r={r} off={off} (decrypt)')
    return out, labs

def columnar_order(w, key):
    rows = math.ceil(N / w)
    cols = {j: [i for i in range(N) if i % w == j] for j in range(w)}
    return np.array([i for j in key for i in cols[j]])   # positions of PT read column by column in key order

def perms_columnar(maxw=8):
    out, labs = [], []
    for w in range(2, maxw + 1):
        for key in itertools.permutations(range(w)):
            o = columnar_order(w, key)
            out.append(o); labs.append(f'columnar w={w} key={key} (encrypt dir)')
            out.append(inv(o)); labs.append(f'columnar w={w} key={key} (decrypt dir)')
    return out, labs

def grid_routes(r, c):
    g = np.arange(r * c).reshape(r, c); routes = {}
    routes['rows'] = g.ravel()
    routes['cols'] = g.T.ravel()
    routes['rows boustro'] = np.concatenate([g[i] if i % 2 == 0 else g[i][::-1] for i in range(r)])
    routes['cols boustro'] = np.concatenate([g[:, j] if j % 2 == 0 else g[:, j][::-1] for j in range(c)])
    def spiral(m):
        res = []; m = m.copy()
        while m.size:
            res += list(m[0]); m = np.rot90(m[1:])
        return np.array(res)
    for k in range(4):
        m = np.rot90(g, k)
        routes[f'spiral cw rot{k}'] = spiral(m)
        routes[f'spiral ccw rot{k}'] = spiral(m.T)
    d = []
    for s in range(r + c - 1):
        d += [g[i, s - i] for i in range(r) if 0 <= s - i < c]
    routes['diagonals'] = np.array(d)
    return routes

def perms_routes():
    out, labs = [], []
    for r in (2, 4, 7, 8, 14, 28):
        c = N // r
        for name, rt in grid_routes(r, c).items():
            for rev in (False, True):
                o = rt[::-1] if rev else rt
                out.append(o); labs.append(f'route {r}x{c} {name}{" reversed" if rev else ""}')
                out.append(inv(o)); labs.append(f'route {r}x{c} {name}{" reversed" if rev else ""} (inverse)')
    return out, labs

def perms_decimation():
    out, labs = [], []
    for k in range(1, N):
        if math.gcd(k, N) != 1: continue
        for s in range(N):
            o = np.array([(s + k * i) % N for i in range(N)])
            out.append(o); labs.append(f'every {k}th letter from {s}')
    for k in range(2, 30):           # Josephus counting-out
        for s in range(N):
            ring = list(range(N)); pos = s; o = []
            while ring:
                pos = (pos + k - 1) % len(ring); o.append(ring.pop(pos))
            o = np.array(o)
            out.append(o); labs.append(f'josephus k={k} start={s}')
            out.append(inv(o)); labs.append(f'josephus k={k} start={s} (inverse)')
    return out, labs

def perms_lines():
    """Ox-plough (boustrophedon) over the scroll's own displayed lines, both parities"""
    lines = ['GRYNIX', 'ERNUMQUEYKI', 'SKEBOWREDNIM', 'UOSDEY', 'WEFNAENOCARN', 'AQUANTANA']
    starts = np.cumsum([0] + [len(l) for l in lines])
    out, labs = [], []
    for par in (0, 1):
        o = []
        for i, l in enumerate(lines):
            seg = list(range(starts[i], starts[i] + len(l)))
            o += seg[::-1] if i % 2 == par else seg
        o = np.array(o); out += [o, o[::-1]]
        labs += [f'ox-plough over scroll lines, reverse {"odd" if par else "even"} lines', f'same, read backwards']
    return out, labs

FAMS = {'Rail fence (2-20 rails, all offsets)': perms_railfence,
        'Columnar, every key up to width 8': perms_columnar,
        'Route / spiral / boustrophedon on all 56-cell rectangles': perms_routes,
        'Decimation + Josephus counting-out': perms_decimation,
        'Ox-plough over the scroll lines (Gorean idea)': perms_lines}

if __name__ == '__main__':
    t0 = time.time(); rnd = random.Random(3)
    c = np.array([A.index(x) for x in CT])
    corpus = load_corpus().replace(' ', '')
    NN = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    out = {'identity_score': float(score_perms(c, np.arange(N)[None])[0]), 'families': {}}
    print('scroll as-is', out['identity_score'])
    allP, allL = [], []
    for fam, fn in FAMS.items():
        P, L = fn(); P = np.array(P)
        s = score_perms(c, P); j = int(np.argmax(s))
        nul = []
        for _ in range(NN):
            sh = c.copy(); rnd.shuffle(sh); nul.append(float(score_perms(sh, P).max()))
        nul = np.array(nul)
        ok = 0; cs = []
        for _ in range(20):
            o = rnd.randrange(len(corpus) - N); pt = np.array([A.index(x) for x in corpus[o:o + N]])
            k = rnd.randrange(len(P)); ct = pt[inv(P[k])]          # c[P[k]] == pt
            sc = score_perms(ct, P); jj = int(np.argmax(sc)); cs.append(float(sc[jj]))
            ok += bool((ct[P[jj]] == pt).all())
        out['families'][fam] = dict(n=len(P), best=float(s[j]), label=L[j],
            text=''.join(A[x] for x in c[P[j]]), null_mean=float(nul.mean()), null_sd=float(nul.std()),
            null_max=float(nul.max()), pct=float((nul < s[j]).mean()), ctrl_solved=ok, ctrl_mean=float(np.mean(cs)))
        print(f'{fam:58s} n={len(P):6d} best {s[j]:.2f} | null {nul.mean():.2f}±{nul.std():.2f} max {nul.max():.2f} '
              f'| pct {(nul < s[j]).mean():.2f} | controls {ok}/20 at {np.mean(cs):.1f} | {time.time() - t0:.0f}s', flush=True)
    json.dump(out, open('out_transpo.json', 'w'), indent=1)
