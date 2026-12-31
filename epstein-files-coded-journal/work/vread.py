"""Check readings against the transcribed rows: encode(reading) must reproduce the rows.
Letters only (punctuation ignored); h/n, I/l/i/j, u/v, g/q folded; '#' and '[x]' are wildcards.
usage: vread.py BATES...   (files trans/EFTA0<B>.txt and read/EFTA0<B>.txt)"""
import sys, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from railfence import encode
from check import read_pairs, FOLD

def lets(s):
    return re.sub(r'[^a-z0-9#]', '', s.lower()).translate(FOLD)

def wild_reading(r):
    r = re.sub(r'\{[^}]*\}', '', r)          # {x} = letter the writer left out: not on the page
    r = r.replace('«', '').replace('»', '')    # «name» = withheld name (its letters are on the page)
    return re.sub(r'\[([^\]]*)\]', lambda m: '#' * len(re.sub(r'[^A-Za-z0-9]', '', m.group(1))), r)

def lev(a, b):
    """edit distance with '#' wildcard; returns (dist, ops list)"""
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            c = 0 if (a[i-1] == b[j-1] or a[i-1] == '#' or b[j-1] == '#') else 1
            D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + c)
    ops = []; i, j = n, m
    while i > 0 or j > 0:
        if i > 0 and j > 0 and D[i][j] == D[i-1][j-1] + (0 if (a[i-1] == b[j-1] or '#' in (a[i-1], b[j-1])) else 1):
            if D[i][j] != D[i-1][j-1]: ops.append(f'{a[i-1]}>{b[j-1]}@{i-1}')
            i -= 1; j -= 1
        elif i > 0 and D[i][j] == D[i-1][j] + 1:
            ops.append(f'-{a[i-1]}@{i-1}'); i -= 1
        else:
            ops.append(f'+{b[j-1]}@{i}'); j -= 1
    return D[n][m], ops[::-1]

def slipdist(r, t, b):
    """Slip-aware alignment of reading letters r to rows t (top) and b (bottom).
    Moves: letter in expected row (0 / 1 if different glyph), letter in the other row (+1, a phase flip),
    extra glyph in a row (+1, with or without a flip), letter left out (+1).  Returns (cost, ops)."""
    INF = 10**9; n, nt, nb = len(r), len(t), len(b)
    eq = lambda x, y: x == y or x == '#' or y == '#'
    best = {(0, 0, 0, 0): (0, None)}
    order = sorted(((i, j, k) for i in range(n + 1) for j in range(nt + 1) for k in range(nb + 1)), key=sum)
    def relax(state, cost, back):
        if cost < best.get(state, (INF,))[0]: best[state] = (cost, back)
    for (i, j, k) in order:
        for p in (0, 1):
            cur = best.get((i, j, k, p))
            if cur is None: continue
            c0 = cur[0]; me = (i, j, k, p)
            for row in (0, 1):
                jj, kk = (j + 1, k) if row == 0 else (j, k + 1)
                if (row == 0 and j >= nt) or (row == 1 and k >= nb): continue
                g = t[j] if row == 0 else b[k]
                if i < n:  # place r[i] in this row
                    c = (0 if eq(r[i], g) else 1) + (0 if row == p else 1)
                    op = [] if eq(r[i], g) else [f"{r[i]}>{g} ({'TB'[row]})"]
                    if row != p: op.append(f"flip before {r[i]}")
                    relax((i + 1, jj, kk, 1 - row), c0 + c, (me, op, (i, row, j if row == 0 else k)))
                for np_ in (0, 1):  # extra glyph
                    relax((i, jj, kk, np_), c0 + 1, (me, [f"+{g} ({'TB'[row]})"], None))
            if i < n:
                relax((i + 1, j, k, p), c0 + 1, (me, [f"-{r[i]}"], None))
    ends = [(best[(n, nt, nb, p)][0], p) for p in (0, 1) if (n, nt, nb, p) in best]
    cost, p = min(ends); st = (n, nt, nb, p); ops = []; align = {}
    while best[st][1] is not None:
        prev, op, pl = best[st][1]; ops = op + ops; st = prev
        if pl: align[pl[0]] = (pl[1], pl[2])
    slipdist.align = align          # reading-letter index -> (row 0/1, letter index in that row)
    return cost, ops

def check_row(T, B, reading):
    et, eb = encode(wild_reading(reading))
    d, ops = slipdist(lets(wild_reading(reading)), lets(T), lets(B))
    return d, ops, [], et, eb

def check_row_strict(T, B, reading):
    et, eb = encode(wild_reading(reading))
    dt, ot = lev(lets(et), lets(T)); db, ob = lev(lets(eb), lets(B))
    return dt + db, ot, ob, et, eb

if __name__ == '__main__':
    tot = 0
    for bates in sys.argv[1:]:
        pairs = read_pairs(f'trans/EFTA0{bates}.txt')
        reads = [l.rstrip('\n') for l in open(f'read/EFTA0{bates}.txt') if l.strip()]
        for k, (p, r) in enumerate(zip(pairs, reads)):
            T, B = p[0], (p[1] if len(p) > 1 else '')
            d, ot, ob, et, eb = check_row(T, B, r)
            tot += d
            if d:
                print(f'{bates} row {k+1} d={d}: {r}\n   T obs {T}\n   T enc {et}  {ot}\n   B obs {B}\n   B enc {eb}  {ob}')
    print('total edits', tot)
