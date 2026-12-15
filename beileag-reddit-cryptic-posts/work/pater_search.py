"""Pater Scientia (eaus0l): search transposition families with a character 4-gram score (letters, space, '.', ',').
English prose scores about -4.0 per character with this table, shuffled text about -7.7.
Each family is first run on a planted control: a 171-character English text (the Salvation + Labour plaintexts)
encrypted with a random key of that family.
Run: /opt/homebrew/bin/python3.11 pater_search.py   (~10 min)"""
import json, os, random, itertools, math, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from translib import *
from ngram import per_char
HERE = os.path.dirname(os.path.abspath(__file__))
P = {p['id']: p for p in json.load(open(os.path.join(HERE, '../src/reddit/arcticshift_posts_author_Beileag.json')))['data']}
REAL = P['eaus0l']['selftext'].replace('\xa0', ' ')    # Reddit stores the 3 double spaces as space + NBSP

def climb_columnar(s, W, inverse, iters=4000, restarts=6, rng=random):
    N = len(s); best = (-99, None)
    f = (lambda o: apply_enc(s, col_perm(N, o))) if inverse else (lambda o: apply_dec(s, col_perm(N, o)))
    for _ in range(restarts):
        o = list(range(W)); rng.shuffle(o); sc = per_char(f(o))
        for _ in range(iters):
            o2 = o[:]; m = rng.random()
            if m < 0.5:
                i, j = rng.sample(range(W), 2); o2[i], o2[j] = o2[j], o2[i]
            elif m < 0.8:
                i, j = sorted(rng.sample(range(W + 1), 2)); seg = o2[i:j]; o2 = o2[:i] + o2[j:]; k = rng.randrange(len(o2) + 1); o2 = o2[:k] + seg + o2[k:]
            else:
                k = rng.randrange(1, W); o2 = o2[k:] + o2[:k]
            s2 = per_char(f(o2))
            if s2 >= sc: o, sc = o2, s2
        if sc > best[0]: best = (sc, o)
    return best[0], 'columnar%s W=%d key=%s' % (' (inverse)' if inverse else '', W, best[1]), f(best[1])

def exhaustive(s, gen):
    best = (-99, '', '')
    for lab, perm in gen(len(s)):
        for d, txt in (('ct=enc(pt)', apply_dec(s, perm)), ('pt=enc(ct)', apply_enc(s, perm))):
            sc = per_char(txt)
            if sc > best[0]: best = (sc, lab + ' ' + d, txt)
    return best

def g_rail(N):
    for k in range(2, 60):
        for off in range(2 * k - 2):
            yield 'rail k=%d off=%d' % (k, off), rail_perm(N, k, off)
    for k in range(3, 7):
        for off in range(2 * k - 2):
            for ro in itertools.permutations(range(k)):
                yield 'redefence k=%d off=%d rows=%s' % (k, off, ro), rail_perm(N, k, off, ro)
def g_route(N):
    for R in range(2, N):
        if N % R: continue
        rts = all_routes(R, N // R)
        for an, a in rts.items():
            for bn, b in rts.items():
                yield 'route %dx%d %s->%s' % (R, N // R, an, bn), route_perm(a, b)
def g_skip(N):
    for d in range(2, N - 1):
        if math.gcd(d, N) == 1:
            for st in range(N): yield 'skip d=%d st=%d' % (d, st), [(st + i * d) % N for i in range(N)]
def g_amsco(N):
    for W in range(2, 8):
        for o in itertools.permutations(range(W)):
            for st in (1, 2): yield 'AMSCO %s start=%d' % (o, st), amsco_perm(N, o, st)
def g_mysz(N):
    for W in range(2, 7):
        for key in weak_orders(W): yield 'Myszkowski %s' % (key,), mysz_perm(N, key)

CONTROL_PT = ('Group of men. Speculated exitence. Truth will expose them. Truth will harm us. Shepards sheparding for the future. '
              'Illuminated. Wrongfully named. Intent misinterpeted. Succeded and failed.')[:171]
rng = random.Random(1215)
def plant(fam):
    N = len(CONTROL_PT)
    if fam == 'rail':
        ro = list(range(5)); rng.shuffle(ro); return apply_enc(CONTROL_PT, rail_perm(N, 5, 2, ro)), 'redefence k=5 off=2 rows=%s' % ro
    if fam == 'route':
        rts = all_routes(9, 19); return apply_enc(CONTROL_PT, route_perm(rts['rows_s0'], rts['spiral_s6'])), 'route 9x19 rows->spiral_s6'
    if fam == 'skip':
        return apply_enc(CONTROL_PT, [(5 + i * 23) % N for i in range(N)]), 'skip d=23 st=5'
    if fam == 'amsco':
        o = list(range(6)); rng.shuffle(o); return apply_enc(CONTROL_PT, amsco_perm(N, o, 1)), 'AMSCO %s start 1' % o
    if fam == 'mysz':
        return apply_enc(CONTROL_PT, mysz_perm(N, (1, 0, 2, 0, 1))), 'Myszkowski (1,0,2,0,1)'

out = ['benchmark: control plaintext %.3f/char; Pater Scientia as posted %.3f/char' % (per_char(CONTROL_PT), per_char(REAL.strip()))]
print(out[0], flush=True)
variants = [('stripped (171)', REAL.strip()), ('with leading space (172)', REAL), ('reversed', REAL.strip()[::-1])]
for fam, gen in (('rail', g_rail), ('route', g_route), ('skip', g_skip), ('amsco', g_amsco), ('mysz', g_mysz)):
    pct, lab = plant(fam)
    c = exhaustive(pct, gen)
    line = '%-6s control [%s]: best %.3f (%s)%s' % (fam, lab, c[0], c[1], ' RECOVERED' if c[2] == CONTROL_PT else '')
    for vn, v in variants:
        b = exhaustive(v, gen); line += ' | %s: best %.3f (%s)' % (vn, b[0], b[1])
    out.append(line); print(line, flush=True)
# columnar hill climb, controls at W = 7, 11, 15, 19
for W in (7, 11, 15, 19):
    o = list(range(W)); rng.shuffle(o)
    ct = apply_enc(CONTROL_PT, col_perm(len(CONTROL_PT), o))
    sc, lab, txt = climb_columnar(ct, W, False, rng=rng)
    line = 'columnar control W=%d: climber best %.3f%s' % (W, sc, ' RECOVERED' if txt == CONTROL_PT else ' (near: %d/%d chars in place)' % (sum(a == b for a, b in zip(txt, CONTROL_PT)), len(CONTROL_PT)))
    out.append(line); print(line, flush=True)
best = []
for W in range(2, 44):
    for inv in (False, True):
        sc, lab, txt = climb_columnar(REAL.strip(), W, inv, rng=rng)
        best.append((sc, lab))
        out.append('Pater columnar W=%d%s: best %.3f' % (W, ' inverse' if inv else '', sc))
best.sort(reverse=True)
line = 'Pater columnar hill-climb, W=2..43 both directions: top scores %s' % ', '.join('%.3f (W=%s)' % (s, l.split('W=')[1].split()[0]) for s, l in best[:5])
out.append(line); print(line)
open(os.path.join(HERE, '../results/pater_search.txt'), 'w').write('\n'.join(out) + '\n')
