"""T2: is EBEORIETEMETHHPITI a transposition of English?  Apply many reading-order families,
score the best of each family, and compare with the same families applied to shuffled-letter nulls."""
import sys, os, itertools, random, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
import lm
N = 18
def perms():
    """yield (family, name, perm) ; perm[i] = source index of output letter i"""
    idx = list(range(N))
    yield 'identity', 'id', idx
    yield 'reverse', 'rev', idx[::-1]
    for k in (5, 7, 11, 13):  # decimation (coprime to 18)
        for o in range(N):
            yield 'decimation', f'step{k}+{o}', [(o + k*i) % N for i in range(N)]
    # rail fence decode (ciphertext written rail by rail)
    for r in range(2, 9):
        pat = []; row, d = 0, 1
        for i in range(N):
            pat.append(row)
            if r > 1:
                if row == 0: d = 1
                elif row == r-1: d = -1
                row += d
        order = sorted(range(N), key=lambda i: (pat[i], i))  # positions in rail order
        p = [0]*N
        for c, pos in enumerate(order): p[pos] = c
        yield 'rail fence', f'{r} rails', p
        yield 'rail fence', f'{r} rails (encode)', order
    # grids: write by rows w wide, read by columns (and variants)
    for w in (2, 3, 6, 9):
        h = N // w
        rows = [list(range(r*w, r*w+w)) for r in range(h)]
        yield 'grid route', f'{h}x{w} by columns', [rows[r][c] for c in range(w) for r in range(h)]
        yield 'grid route', f'{h}x{w} by columns up', [rows[r][c] for c in range(w) for r in reversed(range(h))]
        yield 'grid route', f'{h}x{w} boustrophedon', [x for r in range(h) for x in (rows[r] if r % 2 == 0 else rows[r][::-1])]
        yield 'grid route', f'{h}x{w} column snake', [rows[r][c] for c in range(w) for r in (range(h) if c % 2 == 0 else reversed(range(h)))]
        # spiral
        top, bot, lef, rig = 0, h-1, 0, w-1; sp = []
        while top <= bot and lef <= rig:
            sp += [rows[top][c] for c in range(lef, rig+1)]; top += 1
            sp += [rows[r][rig] for r in range(top, bot+1)]; rig -= 1
            if top <= bot: sp += [rows[bot][c] for c in range(rig, lef-1, -1)]; bot -= 1
            if lef <= rig: sp += [rows[r][lef] for r in range(bot, top-1, -1)]; lef += 1
        yield 'grid route', f'{h}x{w} spiral', sp
    # columnar transposition (full keys) widths 2..7, both directions
    for w in range(2, 8):
        h = -(-N // w)
        for key in itertools.permutations(range(w)):
            cols = [[i for i in range(N) if i % w == c] for c in range(w)]
            enc = [i for c in key for i in cols[c]]          # read columns in key order
            dec = [0]*N
            for c, pos in enumerate(enc): dec[pos] = c
            yield f'columnar w={w}', f'key {"".join(map(str,key))} enc', enc
            yield f'columnar w={w}', f'key {"".join(map(str,key))} dec', dec
PERMS = list(perms())
fams = sorted(set(f for f, _, _ in PERMS))
def best_by_family(text):
    cands = [''.join(text[i] for i in p) for _, _, p in PERMS]
    uniq = sorted(set(cands)); sc = dict(zip(uniq, lm.score(uniq)))
    out = {}
    for (f, name, p), c in zip(PERMS, cands):
        if f not in out or sc[c][0] > out[f][0]: out[f] = (sc[c][0], name, c, sc[c][3])
    return out
tb = best_by_family(LASTP)
random.seed(18)
nulls = {f: [] for f in fams}
NNULL = int(os.environ.get('NNULL', 60))
for t in range(NNULL):
    s = ''.join(random.sample(LASTP, N))
    b = best_by_family(s)
    for f in fams: nulls[f].append(b[f][0])
res = {}
for f in fams:
    v = sorted(nulls[f]); ge = sum(x >= tb[f][0] for x in v) / len(v)
    res[f] = {'best': tb[f], 'null_median': v[len(v)//2], 'null_max': v[-1], 'p_ge': ge}
    print(f'{f:16s} best={tb[f][0]:7.1f} {tb[f][1]:22s} {tb[f][3]:30s} null median={v[len(v)//2]:6.1f} max={v[-1]:6.1f} P(null>=obs)={ge:.2f}')
print('total permutations', len(PERMS))
json.dump({'n_perms': len(PERMS), 'nnull': NNULL, 'families': res}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'results', 'transpo.json'), 'w'))
