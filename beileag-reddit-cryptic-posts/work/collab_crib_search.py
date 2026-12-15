"""Collaboration (eb2m61): crib search for transposition families that would turn the post into a URL
starting 'https://privnote.com/' (the only URL whose fixed part fits the character multiset).
Every family is first run on a planted control (same length, random key) to prove the search finds it.
Run: /opt/homebrew/bin/python3.11 collab_crib_search.py   (~2-4 min)"""
import json, os, random, itertools, math, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translib import *
HERE = os.path.dirname(os.path.abspath(__file__))
P = {p['id']: p for p in json.load(open(os.path.join(HERE, '../src/reddit/arcticshift_posts_author_Beileag.json')))['data']}
CRIB = 'https://privnote.com/'

def ok(pt): return pt.startswith(CRIB)

def fam_columnar(s):
    """exhaustive over ALL keys for W<=24 by backtracking on the crib, both reading directions, columns up or down for W<=10."""
    hits = []; N = len(s)
    for W in range(2, 25):
        rows = -(-N // W); full = N % W or W
        lens = [rows if c < full else rows - 1 for c in range(W)]
        cells = {c: [r * W + c for r in range(lens[c])] for c in range(W)}
        dirs = (1, -1) if W <= 10 else (1,)
        # (a) ct = columns of the plaintext grid
        def rec(pos, used, order):
            if len(hits) > 5: return
            if pos == N:
                hits.append(('columnar W=%d' % W, list(order))); return
            for c in range(W):
                if c in used: continue
                chunk = s[pos:pos + lens[c]]
                for d in dirs:
                    cl = cells[c] if d == 1 else cells[c][::-1]
                    if all(p >= len(CRIB) or CRIB[p] == ch for p, ch in zip(cl, chunk)):
                        used.add(c); order.append((c, d)); rec(pos + lens[c], used, order); used.discard(c); order.pop()
        rec(0, set(), [])
        # (b) plaintext = columns of the ciphertext grid (inverse direction)
        cols = [s[c::W] for c in range(W)]
        def rec2(pos, used, order):
            if pos >= len(CRIB):
                hits.append(('inverse-columnar W=%d' % W, list(order))); return
            for c in range(W):
                if c in used: continue
                for d in dirs:
                    col = cols[c] if d == 1 else cols[c][::-1]
                    seg = CRIB[pos:pos + len(col)]
                    if col[:len(seg)] == seg:
                        used.add(c); order.append((c, d)); rec2(pos + len(col), used, order); used.discard(c); order.pop()
        rec2(0, set(), [])
    return hits

def perms_rail(N):
    for k in range(2, N):
        for off in range(2 * k - 2):
            yield 'rail k=%d off=%d' % (k, off), rail_perm(N, k, off)
    for k in range(3, 8):
        for off in range(2 * k - 2):
            for ro in itertools.permutations(range(k)):
                yield 'redefence k=%d off=%d rows=%s' % (k, off, ro), rail_perm(N, k, off, ro)

def perms_route(N):
    for R in range(2, N):
        if N % R: continue
        rts = all_routes(R, N // R)
        for an, a in rts.items():
            for bn, b in rts.items():
                yield 'route %dx%d write %s read %s' % (R, N // R, an, bn), route_perm(a, b)

def perms_skip(N):
    for d in range(2, N - 1):
        if math.gcd(d, N) != 1: continue
        for st in range(N):
            yield 'skip d=%d start=%d' % (d, st), [(st + i * d) % N for i in range(N)]

def perms_amsco(N):
    for W in range(2, 9):
        for o in itertools.permutations(range(W)):
            for st in (1, 2):
                yield 'AMSCO key=%s start=%d' % (o, st), amsco_perm(N, o, st)

def perms_mysz(N):
    for W in range(2, 8):
        for key in weak_orders(W):
            yield 'Myszkowski key=%s' % (key,), mysz_perm(N, key)

def perms_double(N):
    P1 = {W: [(o, col_perm(N, o)) for o in itertools.permutations(range(W))] for W in range(2, 7)}
    for W1 in range(2, 7):
        for W2 in range(2, 7):
            for o2, p2 in P1[W2]:
                for o1, p1 in P1[W1]:
                    yield 'double columnar %s then %s' % (o1, o2), [p1[j] for j in p2]

def perm_search(s, gen):
    hits = []
    for lab, perm in gen(len(s)):
        if ok(apply_dec(s, perm)): hits.append((lab, 'ct=enc(pt)'))
        if ok(apply_enc(s, perm)): hits.append((lab, 'pt=enc(ct)'))
        if len(hits) > 5: break
    return hits

FAMS = [('columnar (all keys W<=24; up/down columns W<=10)', None), ('rail fence + redefence', perms_rail), ('route (full grids)', perms_route),
        ('skip / decimation', perms_skip), ('AMSCO W<=8', perms_amsco), ('Myszkowski W<=7', perms_mysz), ('double columnar W1,W2<=6', perms_double)]

def run(s, fam):
    name, gen = fam
    return fam_columnar(s) if gen is None else perm_search(s, gen)

random.seed(2019)
fake = 'https://privnote.com/Xk9TzJ1hY#Mn5yOti2Z'   # same length (40) and shape as the post
def plant(name):
    N = len(fake)
    if name.startswith('columnar'):
        o = list(range(13)); random.shuffle(o); return apply_enc(fake, col_perm(N, o)), 'columnar W=13 key %s' % o
    if name.startswith('rail'):
        ro = list(range(6)); random.shuffle(ro); return apply_enc(fake, rail_perm(N, 6, 3, ro)), 'redefence k=6 off=3 rows %s' % ro
    if name.startswith('route'):
        rts = all_routes(5, 8); a = rts['spiral_s3']; b = rts['diag_boustro_s5']; return apply_enc(fake, route_perm(a, b)), 'route 5x8 spiral_s3 -> diag_boustro_s5'
    if name.startswith('skip'):
        return apply_enc(fake, [(7 + i * 13) % N for i in range(N)]), 'skip d=13 start=7'
    if name.startswith('AMSCO'):
        o = list(range(7)); random.shuffle(o); return apply_enc(fake, amsco_perm(N, o, 2)), 'AMSCO %s start 2' % o
    if name.startswith('Mysz'):
        return apply_enc(fake, mysz_perm(N, (2, 0, 2, 1, 0, 3))), 'Myszkowski (2,0,2,1,0,3)'
    if name.startswith('double'):
        return apply_enc(apply_enc(fake, col_perm(N, [3, 1, 4, 0, 2])), col_perm(N, [2, 5, 0, 3, 1, 4])), 'double (3,1,4,0,2) then (2,5,0,3,1,4)'

real = P['eb2m61']['selftext']
variants = [('post as stored (leading space, 41)', real), ('stripped (40)', real.strip()), ('stripped, reversed', real.strip()[::-1])]
out = []
t0 = time.time()
for fam in FAMS:
    pct, lab = plant(fam[0])
    ch = run(pct, fam)
    found = any(True for h in ch)
    line = '%-52s control [%s]: %s' % (fam[0], lab, 'FOUND' if found else 'missed')
    for vn, v in variants:
        h = run(v, fam)
        line += ' | %s: %d hits' % (vn, len(h))
    out.append(line); print(line, '(%.0fs)' % (time.time() - t0), flush=True)
open(os.path.join(HERE, '../results/collab_crib_search.txt'), 'w').write('\n'.join(out) + '\n')
