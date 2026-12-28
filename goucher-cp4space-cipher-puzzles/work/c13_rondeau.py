"""Cipher 13 (Intercardinal): Noah John Rondeau's journal code (the Adirondack hermit; broken by
Dave Greene), drawn by Goucher in Mathematica as vector line art in src/wayback/13_cipher13.pdf.

How it works (found by parsing the PDF paths; all strokes sit on a grid of unit u = 16.39 pt)
* Every straight stroke of length 1 (or sqrt 2) is ONE letter. It points from a root to a tip in one of
  the 8 compass directions. The tip may carry a small circle or a short cross-tick. Key:
      plain : NE=A SE=B SW=C NW=D   N=N  E=E  S=S  (W = horizontal with a small blob)
      tick  : N=F E=G S=H W=I       NE=J SE=K SW=L NW=M
      circle: N=O E=P S=Q W=R       NE=T SE=U SW=V NW=X
      box on top of a N stroke = Y
  (N, E, S, W are the cardinal letters; the rest of the alphabet is filled in around them. X and Z do
  not occur in the text: X = circled NW is inferred from the pattern, Z is unknown.)
* Letters of a word are joined into one drawing: arms share a root, a chain continues from a tip, and
  a circled tip can be shared by the next letter(s), drawn backwards into the same circle (PUT in
  COMPUTER, TO TOM, BUT). Decorated end = tip; a plain stroke is rooted on its baseline end (with
  one chain exception, see glyph_tokens). Reading order: leftmost root first, its arms in the order
  W NW SW | N S | NE SE E, a chain into a root on a tip just read, then the next root.
* Half-ellipse (dowbleth) on a stroke = double letter (LL, PP, SS...). Quarter-ellipse (delayed
  dowbleth) = X Y X: the letter is repeated after the next letter.
* Asterisk = comma, filled sun = full stop.
Plaintext ends: ...YOU WILL NEED THE PASSWORD, WHICH IS SWORDS, TO ENTER THE PROTECTED AREA.
Password: swords (oracle OK). First key guess came from an AZdecrypt-style homophonic solve of the
stroke classes (orientation x end decoration x half-plane), which read most of the text directly; the
systematic key above was then read off and the drawing rules fixed so the whole text decodes cleanly.
"""
import os, re, sys, zlib, math
from collections import defaultdict
HERE = os.path.dirname(os.path.abspath(__file__)); B = HERE + '/..'

# ---------- 1. read the vector paths ----------
pdf = open(B + '/src/wayback/13_cipher13.pdf', 'rb').read()
m = re.search(rb'stream\r?\n', pdf)
content = zlib.decompressobj().decompress(pdf[m.end():]).decode('latin1')
prims, path, stack = [], [], []
for t in content.split():
    if re.fullmatch(r'-?[\d.]+', t): stack.append(float(t)); continue
    if t in ('m', 'l'): path.append((t, stack[-2], stack[-1]))
    elif t == 'c': path.append(('c',) + tuple(stack[-6:]))
    elif t == 'h': path.append(('h',))
    elif t in ('S', 'f*', 'n'):
        if t != 'n' and path: prims.append((t, path))
        path = []
    stack = []
U = 16.39
BASES = [34.679 + 57.37 * k for k in range(9)]           # row baselines (3.5 u apart)
X0 = 52.901
def gx(x): return round((x - X0) / U * 10) / 10
items = []
for op, p in prims:                                       # absolute coordinates in units of u
    sig = ''.join(s[0] for s in p)
    pts = [((s[-2] - X0) / U, s[-1] / U) for s in p if s[0] in 'mlc']
    xs = [a for a, b in pts]; ys = [b for a, b in pts]
    cen = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
    it = dict(pts=pts, cen=cen)
    if sig == 'ml':
        L = math.dist(pts[0], pts[1])
        it.update(k='tick' if L < 0.5 else 'seg', a=pts[0], b=pts[1], L=round(L, 2))
    elif sig.startswith('mcccccccc'):
        it.update(k=('dot' if op == 'f*' else 'circ') + ('B' if (max(xs) - min(xs)) / 2 > 0.15 else ''), a=cen)
    elif sig == 'mllll':
        it.update(k='box', a=cen)
    else:
        it.update(k='arc2' if sig.count('c') == 2 else 'arc4', a=pts[0])
    items.append(it)

# ---------- 2. glyphs = connected groups of primitives ----------
def samples(it):
    if it['k'].startswith(('circ', 'dot')):
        r = 0.2 if it['k'].endswith('B') else 0.1; (x, y) = it['a']
        return [(x + r * math.cos(k * math.pi / 4), y + r * math.sin(k * math.pi / 4)) for k in range(8)]
    P = it['pts']; out = []
    for (ax, ay), (bx, by) in zip(P, P[1:] or P):
        out += [(ax + (bx - ax) * t / 8, ay + (by - ay) * t / 8) for t in range(9)]
    return out
par = list(range(len(items)))
def find(i):
    while par[i] != i: par[i] = par[par[i]]; i = par[i]
    return i
S = [samples(it) for it in items]
for i in range(len(items)):
    for j in range(i):
        if abs(items[i]['cen'][1] - items[j]['cen'][1]) > 4: continue
        if any(abs(p[0] - q[0]) < 0.13 and abs(p[1] - q[1]) < 0.13 for p in S[i] for q in S[j]):
            par[find(i)] = find(j)
groups = defaultdict(list)
for i, it in enumerate(items): groups[find(i)].append(it)
BASES_U = [b / U for b in BASES]
glyphs = []
for g in groups.values():                                  # glyph row = row of its middle; y relative to it
    cy = sorted(it['cen'][1] for it in g)[len(g) // 2]
    row = min(range(9), key=lambda r: abs(cy - BASES_U[r]))
    def rel(q): return (round(q[0], 1), round(q[1] - BASES_U[row], 1))
    for it in g:
        it['row'] = row
        for k in ('a', 'b'):
            if k in it: it[k] = rel(it[k])
        it['pts'] = [rel(q) for q in it['pts']]
    glyphs.append(g)
glyphs.sort(key=lambda g: (g[0]['row'], min(q[0] for it in g for q in it['pts'])))

# ---------- 3. strokes -> letters ----------
DIRN = {(1, 0): 'E', (1, -1): 'NE', (0, -1): 'N', (-1, -1): 'NW', (-1, 0): 'W', (-1, 1): 'SW', (0, 1): 'S', (1, 1): 'SE'}
KEY = {('NE', ''): 'A', ('SE', ''): 'B', ('SW', ''): 'C', ('NW', ''): 'D', ('N', ''): 'N', ('S', ''): 'S',
       ('E', ''): 'E', ('W', ''): 'E', ('W', 'dot'): 'W', ('E', 'dot'): 'W',
       ('N', 't'): 'F', ('E', 't'): 'G', ('S', 't'): 'H', ('W', 't'): 'I',
       ('NE', 't'): 'J', ('SE', 't'): 'K', ('SW', 't'): 'L', ('NW', 't'): 'M',
       ('N', 'o'): 'O', ('E', 'o'): 'P', ('S', 'o'): 'Q', ('W', 'o'): 'R',
       ('NE', 'o'): 'T', ('SE', 'o'): 'U', ('SW', 'o'): 'V', ('NW', 'o'): 'X', ('N', 'box'): 'Y'}
TIE = {'W': 0, 'NW': 1, 'SW': 2, 'N': 0, 'S': 1, 'NE': 0, 'SE': 1, 'E': 2}   # order of arms on one root
def near(p, q, r): return abs(p[0] - q[0]) <= r and abs(p[1] - q[1]) <= r
def segdist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]; t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (a[0] + t * dx, a[1] + t * dy)), t
def key(p): return (round(p[0], 1), round(p[1], 1))

def baseline_reach(s0, strokes):
    seen, todo = {id(s0)}, [s0]
    while todo:
        s = todo.pop()
        if abs(s['a'][1]) < 0.05 or abs(s['b'][1]) < 0.05: return True
        for o in strokes:
            if id(o) not in seen and any(near(p, q, 0.25) for p in (s['a'], s['b']) for q in (o['a'], o['b'])):
                seen.add(id(o)); todo.append(o)
    return False

def glyph_tokens(g):
    """token list [letter, arcs] for one connected drawing, in reading order (punctuation included)"""
    segs, star = [], []
    for it in g:
        if it['k'] != 'seg': continue
        a, b = it['a'], it['b']
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if it['L'] == 0.99 or (abs(a[0] - b[0]) < 0.05 and abs(a[1] + b[1]) < 0.05 and abs(abs(a[1]) - 0.5) < 0.05):
            star.append(mid); continue                          # asterisk / sun rays
        segs.append((a, b))
    dots = [it['a'] for it in g if it['k'] == 'dot']; sun = [it['a'] for it in g if it['k'] == 'dotB']
    circ = [it['a'] for it in g if it['k'] == 'circ']; ticks = [it for it in g if it['k'] == 'tick']
    boxes = [it['a'] for it in g if it['k'] == 'box']; arcs = [it for it in g if it['k'] in ('arc2', 'arc4')]
    punct, centres = [], []
    for q in sorted([m for m in star] + [p for p in sun]):
        if not centres or abs(q[0] - centres[-1]) > 0.3: centres.append(q[0])
    for cx in centres:
        punct.append((round(cx, 1), '.' if any(abs(p[0] - cx) < 0.2 for p in sun) else ','))
    strokes = []
    for a, b in segs:
        mid = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        if any(abs(mid[0] - cx) < 0.1 and abs(mid[1]) < 0.05 and abs(a[1] - b[1]) < 0.05 for cx, _ in punct):
            continue                                            # horizontal ray of a star / sun
        deco = {0: '', 1: ''}
        for k, e in ((0, a), (1, b)):
            # a circled tip stops at the rim (0.1 from the centre); a stroke reaching the centre of
            # another letter's circle is not itself circled
            if any(0.05 < math.dist(c, e) < 0.2 for c in circ): deco[k] = 'o'
            if any(near(bx, e, 0.25) for bx in boxes): deco[k] = 'box'
        for t in ticks:
            tm = ((t['a'][0] + t['b'][0]) / 2, (t['a'][1] + t['b'][1]) / 2); dd, tt = segdist(tm, a, b)
            if dd < 0.1: deco[0 if tt < 0.5 else 1] = 't'
        dot = any(segdist(p, a, b)[0] < 0.1 for p in dots)
        strokes.append(dict(a=a, b=b, deco=deco, dot=dot, arc=''))
    for ar in arcs:                                             # an ellipse arc touches / straddles its stroke
        P = ar['pts'] + [((ar['pts'][0][0] + ar['pts'][-1][0]) / 2, (ar['pts'][0][1] + ar['pts'][-1][1]) / 2)]
        st = min(strokes, key=lambda s: min(segdist(q, s['a'], s['b'])[0] for q in P))
        st['arc'] += 'A' if ar['k'] == 'arc2' else 'B'
    # roots: decorated end = tip; plain horizontal = root on the left (W has its blob and points west);
    # other plain strokes are rooted on the baseline end, unless that end is free and the other end is a
    # junction rooting a decorated arm, with the free end not left of it (a chain shifted off the
    # baseline, ...OU|RNA|LS...). In a drawing that does not touch the baseline (BUT, hung on a comma)
    # a free end left of such a junction is the root (chain read left to right).
    deg = defaultdict(int)
    for s in strokes: deg[key(s['a'])] += 1; deg[key(s['b'])] += 1
    for s in strokes:                                           # strokes of a drawing hanging off the baseline
        s['float'] = not baseline_reach(s, strokes)
    droot = set()
    for s in strokes:
        d = s['deco']
        if d[0] and not d[1]: droot.add(key(s['b']))
        if d[1] and not d[0]: droot.add(key(s['a']))
    for s in strokes:
        a, b, d = s['a'], s['b'], s['deco']
        if d[0] and not d[1]: r, t, dec = b, a, d[0]
        elif d[1] and not d[0]: r, t, dec = a, b, d[1]
        elif abs(a[1] - b[1]) < 0.05: r, t, dec = ((a, b) if a[0] < b[0] else (b, a)) + ('',)
        else:
            r, t = sorted([a, b], key=lambda e: abs(e[1]))       # baseline end first
            dec = ''
            if key(t) in droot and deg[key(r)] == 1 and r[0] >= t[0] - 0.05: r, t = t, r
            elif s['float'] and key(r) in droot and deg[key(t)] == 1 and t[0] < r[0] - 0.05: r, t = t, r
        if s['dot']:
            dec = 'dot'; r, t = ((b, a) if a[0] < b[0] else (a, b))    # W points west
        v = (t[0] - r[0], t[1] - r[1]); mm = max(abs(v[0]), abs(v[1]))
        dn = DIRN[(round(v[0] / mm), round(v[1] / mm))]
        s.update(r=r, t=t, dn=dn, L=KEY.get((dn, dec), '?'),
                 tipc=(r[0] + round(v[0] / mm), r[1] + round(v[1] / mm)))   # ideal grid tip
    # components of the letter strokes (punctuation removed): shared ends or a shared tip circle
    n = len(strokes); comp = list(range(n))
    def cf(i):
        while comp[i] != i: i = comp[i]
        return i
    for i in range(n):
        for j in range(i):
            A, Bs = strokes[i], strokes[j]
            if any(near(p, q, 0.12) for p in (A['a'], A['b']) for q in (Bs['a'], Bs['b'])) or near(A['tipc'], Bs['tipc'], 0.12):
                comp[cf(i)] = cf(j)
    comps = defaultdict(list)
    for i, s in enumerate(strokes): comps[cf(i)].append(s)
    comps = sorted(comps.values(), key=lambda c: min(min(s['a'][0], s['b'][0]) for s in c))
    # reading order inside a component: start at the leftmost root (nearest the baseline, then top),
    # read its arms (W NW SW | N S | NE SE E), follow a chain into a root sitting on a tip just read,
    # then continue with the next unread root
    def order(c):
        roots = defaultdict(list)
        for s in c: roots[key(s['r'])].append(s)
        done, out = set(), []
        def visit(rk):
            done.add(rk)
            arms = sorted(roots[rk], key=lambda s: (round(s['tipc'][0] - s['r'][0]), TIE[s['dn']]))
            for s in arms:
                out.append([s['L'], s['arc']])
                tk = key(s['tipc'])
                for rr in roots:
                    if rr not in done and near(rr, tk, 0.12): visit(rr)
        while len(done) < len(roots):
            rk = min((r for r in roots if r not in done), key=lambda r: (r[0], abs(r[1]), r[1]))
            visit(rk)
        return out
    toks, placed = [], set()
    for c in comps:
        toks += order(c)
        for cx, p in punct:                                    # a stop follows the word touching its left ray
            if cx not in placed and any(near(e, (cx - 0.5, 0), 0.15) for s in c for e in (s['a'], s['b'])):
                toks.append([p, '']); placed.add(cx)
    for cx, p in punct:                                        # (otherwise it sits at the end of its drawing)
        if cx not in placed: toks.append([p, ''])
    return toks

def expand(toks):
    """apply dowbleths (B: XX) and delayed dowbleths (A: X ? X)"""
    out, pend = [], []
    def put(c):
        nonlocal pend
        out.append(c)
        if c in ',.': return
        fire, pend = pend, []
        for f in fire: put(f)
    for L, arc in toks:
        older, pend = pend, []
        out.append(L)
        if 'B' in arc: out.append(L)
        if 'A' in arc: pend.append(L)
        for f in older: put(f)
    return out + pend

stream = []
for g in glyphs: stream += glyph_tokens(g)
text = ''.join(expand(stream))
print(text)
open(B + '/results/13_plain.txt', 'w').write(text + '\n')
