"""Reproduce every number quoted in index.html; writes results.json.

Run from this folder:  /opt/homebrew/bin/python3.11 analysis.py
Needs grids.json (from extract_grids.py) and qr_decode.py.
"""
import json, re, sys, itertools, os
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qr_decode

N = 15
G = json.load(open('grids.json'))['grids']
P = {k: np.array([[int(c) for c in r] for r in v]) for k, v in G.items()}
A = P['TL']
rng = np.random.default_rng(20261203)
out = {}

# ------------------------------------------------------------------ stage 1
BIN = ('1111111001001011111111000001010010010000011011101001000010111011011101010010010111011011101'
       '0001110101110110000010111010100000111111110101010111111100000000001110000000011111011110011'
       '0101010010000000110110101101010101110101001111001010011010000010001100000110110101001000000'
       '0000000011001101111001111111010001111001101000001001101100011011011101010101010001011011101'
       '01000100011110101110101101111000000100000101011000101011111111101101111000010')
assert len(BIN) == 441
qm = [[int(BIN[r * 21 + c]) for c in range(21)] for r in range(21)]
q = qr_decode.decode(qm)
out['stage1'] = {k: q[k] for k in ('ecl', 'mask', 'format_bit_errors', 'rs_errors_corrected', 'modes', 'text')}
print('stage 1 QR:', out['stage1'])

# ------------------------------------------------------------------ piece identities
D4 = {'identity': A, 'rot90ccw': np.rot90(A, 1), 'rot180': np.rot90(A, 2), 'rot90cw': np.rot90(A, 3),
      'transpose': A.T, 'antitranspose': np.rot90(A, 2).T, 'fliplr': np.fliplr(A), 'flipud': np.flipud(A)}
ident = {}
for piece in ('TL', 'TR', 'BL', 'BR'):
    ident[piece] = [n for n, M in D4.items() if (M == P[piece]).all()]
out['identities'] = ident
out['BR_is_flipud_TR'] = bool((P['BR'] == np.flipud(P['TR'])).all())
out['black_cells'] = int(A.sum())
out['centre_black'] = bool(A[7, 7])
print('identities:', ident)


def rand_grid(k=57):
    M = np.zeros(N * N, int)
    M[rng.choice(N * N, k, replace=False)] = 1
    return M.reshape(N, N)


# ------------------------------------------------------------------ turning grille test
orbits, seen = [], set()
for r in range(N):
    for c in range(N):
        if (r, c) == (7, 7) or (r, c) in seen:
            continue
        o, rr, cc = [(r, c)], r, c
        for _ in range(3):
            rr, cc = cc, N - 1 - rr
            o.append((rr, cc))
        seen.update(o)
        orbits.append(o)


def orbit_hist(M):
    return np.bincount([sum(M[p] for p in o) for o in orbits], minlength=5)


h = orbit_hist(A)
sims = []
for _ in range(20000):
    M = np.zeros(N * N, int)
    M[rng.choice([i for i in range(N * N) if i != 112], 56, replace=False)] = 1
    sims.append(orbit_hist(M.reshape(N, N))[1])
sims = np.array(sims)
out['grille'] = {'orbits': len(orbits), 'orbit_hist_0to4': h.tolist(),
                 'valid_grille_needs': [0, 56, 0, 0, 0],
                 'random_singles_mean': round(float(sims.mean()), 2), 'random_singles_sd': round(float(sims.std()), 2),
                 'p_singles_ge_obs': round(float((sims >= h[1]).mean()), 4)}
print('grille:', out['grille'])

# ------------------------------------------------------------------ row / column dispersion
def disp(v):
    return float(((v - v.mean()) ** 2).sum())


rows, cols = A.sum(1), A.sum(0)
nr = [disp(rand_grid().sum(1)) for _ in range(20000)]
nc = np.array(nr)
out['counts'] = {'rows': rows.tolist(), 'cols': cols.tolist(),
                 'col_dispersion': round(disp(cols), 1), 'row_dispersion': round(disp(rows), 1),
                 'null_dispersion_mean': round(float(nc.mean()), 1),
                 'p_col_dispersion': float((nc >= disp(cols)).mean()),
                 'p_row_dispersion_low': round(float((nc <= disp(rows)).mean()), 4)}
print('counts:', out['counts'])


# period-3 sparse lines (best over periods 3-5 and residues, so the null searches the same way)
def period_stat(M):
    best = 0
    for per in (3, 4, 5):
        for res in range(per):
            nrow = len(range(res, N, per)) * N
            exp = M.sum() * nrow / (N * N)
            best = max(best, (exp - M[res::per].sum()) / exp + (exp - M[:, res::per].sum()) / exp)
    return best


s0 = period_stat(A)
ns = np.array([period_stat(rand_grid()) for _ in range(20000)])
out['period3'] = {'rows_mod3': [int(A[r::3].sum()) for r in range(3)], 'cols_mod3': [int(A[:, r::3].sum()) for r in range(3)],
                  'p_searched': round(float((ns >= s0).mean()), 4)}
print('period-3:', out['period3'])


def adj(M):
    return int((M[:, 1:] & M[:, :-1]).sum() + (M[1:] & M[:-1]).sum())


na = np.array([adj(rand_grid()) for _ in range(20000)])
out['adjacency'] = {'obs': adj(A), 'null_mean': round(float(na.mean()), 1), 'null_sd': round(float(na.std()), 1),
                    'p_le_obs': round(float((na <= adj(A)).mean()), 4)}
print('adjacency:', out['adjacency'])


# ------------------------------------------------------------------ reading orders
def orders():
    idx = [(r, c) for r in range(N) for c in range(N)]
    yield 'rows', idx
    yield 'cols', [(r, c) for c in range(N) for r in range(N)]
    yield 'boustro_rows', [(r, (c if r % 2 == 0 else N - 1 - c)) for r in range(N) for c in range(N)]
    yield 'boustro_cols', [((r if c % 2 == 0 else N - 1 - r), c) for c in range(N) for r in range(N)]
    sp, t, b, l, rr = [], 0, N - 1, 0, N - 1
    while t <= b and l <= rr:
        sp += [(t, c) for c in range(l, rr + 1)]
        sp += [(r, rr) for r in range(t + 1, b + 1)]
        if t < b:
            sp += [(b, c) for c in range(rr - 1, l - 1, -1)]
        if l < rr:
            sp += [(r, l) for r in range(b - 1, t, -1)]
        t, b, l, rr = t + 1, b - 1, l + 1, rr - 1
    yield 'spiral_in', sp
    yield 'spiral_out', sp[::-1]
    yield 'diag', sorted(idx, key=lambda p: (p[0] + p[1], p[0]))
    yield 'antidiag', sorted(idx, key=lambda p: (p[0] - p[1], p[0]))


ORD = list(orders())


def transforms(M):
    for k in range(8):
        X = np.rot90(M, k % 4)
        yield k, (X.T if k >= 4 else X)


def bit_text_battery(M, keep=False):
    """5-bit A1Z26 and 6/7/8-bit ASCII readings; score = share of letters(/space)."""
    best, top = 0, []
    for tn, X in transforms(M):
        for on, o in ORD:
            bits = [int(X[r][c]) for r, c in o]
            for inv in (0, 1):
                bb = ''.join(str(b ^ inv) for b in bits)
                for k in (5, 6, 7, 8):
                    for off in range(k):
                        for rev in (0, 1):
                            ch = [bb[i:i + k] for i in range(off, len(bb) - k + 1, k)]
                            vals = [int(c[::-1] if rev else c, 2) for c in ch]
                            if k == 5:
                                sc = sum(1 <= v <= 26 for v in vals) / len(vals)
                                s = ''.join(chr(64 + v) if 1 <= v <= 26 else '_' for v in vals)
                            else:
                                sc = sum(65 <= v <= 90 or 97 <= v <= 122 or v == 32 for v in vals) / len(vals)
                                s = ''.join(chr(v) if 32 <= v < 127 else '.' for v in vals)
                            if sc > best:
                                best = sc
                            if keep:
                                top.append((sc, f't{tn} {on} inv{inv} {k}-bit off{off} rev{rev}', s))
    if keep:
        top.sort(reverse=True)
        return best, top[:5]
    return best


b0, top = bit_text_battery(A, keep=True)
nb = np.array([bit_text_battery(rand_grid()) for _ in range(60)])
out['bit_text'] = {'readings': 8 * len(ORD) * 2 * (5 + 6 + 7 + 8) * 2, 'best_score': round(b0, 3),
                   'null_best_mean': round(float(nb.mean()), 3), 'null_best_max': round(float(nb.max()), 3),
                   'top': [[round(a, 3), b, c] for a, b, c in top]}
print('bit-text battery:', out['bit_text']['best_score'], 'null', out['bit_text']['null_best_mean'])

# ------------------------------------------------------------------ Morse
MORSE = {'.-': 'A', '-...': 'B', '-.-.': 'C', '-..': 'D', '.': 'E', '..-.': 'F', '--.': 'G', '....': 'H', '..': 'I',
         '.---': 'J', '-.-': 'K', '.-..': 'L', '--': 'M', '-.': 'N', '---': 'O', '.--.': 'P', '--.-': 'Q', '.-.': 'R',
         '...': 'S', '-': 'T', '..-': 'U', '...-': 'V', '.--': 'W', '-..-': 'X', '-.--': 'Y', '--..': 'Z'}
morse = []
for tn, X in transforms(A):
    s = ''.join(map(str, X.ravel()))
    o, cur = '', ''
    for m in re.finditer(r'0+|1+', s):
        g = m.group()
        if g[0] == '1':
            cur += '.' if len(g) == 1 else '-'
        elif len(g) >= 2:
            if cur:
                o += MORSE.get(cur, '?')
            cur = ''
            if len(g) >= 7:
                o += ' '
    if cur:
        o += MORSE.get(cur, '?')
    morse.append([tn, o])
out['morse_rows'] = morse[:2]

# ------------------------------------------------------------------ Braille (2x3 cells, gap 0/1 col, 0/1 row)
BR = {'a': '1', 'b': '12', 'c': '14', 'd': '145', 'e': '15', 'f': '124', 'g': '1245', 'h': '125', 'i': '24',
      'j': '245', 'k': '13', 'l': '123', 'm': '134', 'n': '1345', 'o': '135', 'p': '1234', 'q': '12345',
      'r': '1235', 's': '234', 't': '2345', 'u': '136', 'v': '1236', 'w': '2456', 'x': '1346', 'y': '13456',
      'z': '1356'}
BRI = {frozenset(int(d) for d in v): k for k, v in BR.items()}
BPOS = {1: (0, 0), 2: (1, 0), 3: (2, 0), 4: (0, 1), 5: (1, 1), 6: (2, 1)}


def braille_best(M):
    best = 0
    for tn, X in transforms(M):
        for sx in (2, 3):
            for sy in (3, 4):
                for ox in range(sx):
                    for oy in range(sy):
                        ok = tot = 0
                        for by in range(oy, N - 2, sy):
                            for bx in range(ox, N - 1, sx):
                                dots = frozenset(d for d, (r, c) in BPOS.items() if X[by + r, bx + c])
                                if dots:
                                    tot += 1
                                    ok += dots in BRI
                        best = max(best, ok / max(tot, 1))
    return best


br0 = braille_best(A)
nbr = np.array([braille_best(rand_grid()) for _ in range(200)])
out['braille'] = {'best_letter_share': round(br0, 3), 'null_mean': round(float(nbr.mean()), 3),
                  'p': round(float((nbr >= br0).mean()), 3)}
print('braille:', out['braille'])

# ------------------------------------------------------------------ seven-segment (3x5 cell, 1 cell per segment)
SEG = {(0, 1), (1, 2), (3, 2), (4, 1), (3, 0), (1, 0), (2, 1)}
on = sum(int(A[br + r, bc + c]) for br in range(0, N, 5) for bc in range(0, N, 3) for (r, c) in SEG)
out['seven_segment'] = {'blacks_on_segment_cells': on, 'expected_by_chance': round(57 * 7 / 15, 1)}

# ------------------------------------------------------------------ grid as a mask over the stage-1 QR
Q = np.array(qm)
mb = 0
for tn, X in transforms(A):
    for oy in range(7):
        for ox in range(7):
            sub = Q[oy:oy + 15, ox:ox + 15]
            mb = max(mb, float((X == sub).mean()), float((X != sub).mean()))
out['qr_crop_best_agreement'] = round(mb, 3)

# ------------------------------------------------------------------ overlays / stacking of the 4 pieces
F = np.ones((7, 7), int); F[1:6, 1:6] = 0; F[2:5, 2:5] = 1
DL = [M for _, M in transforms(A)]


def finder(M):
    best = 0
    for inv in (0, 1):
        X = M ^ inv
        for y in range(M.shape[0] - 6):
            for x in range(M.shape[1] - 6):
                best = max(best, float((X[y:y + 7, x:x + 7] == F).mean()))
    return best


fb = 0
for combo in itertools.product(range(8), repeat=4):
    M = np.zeros((30, 30), int)
    M[0::2, 0::2], M[0::2, 1::2], M[1::2, 0::2], M[1::2, 1::2] = (DL[i] for i in combo)
    fb = max(fb, finder(M))
    fb = max(fb, finder(np.block([[DL[combo[0]], DL[combo[1]]], [DL[combo[2]], DL[combo[3]]]])))
out['qr_finder_best_30x30'] = round(fb, 3)
out['qr_finder_single_needed'] = 1.0
print('finder best in 2x8^4 30x30 layouts:', fb)

# ------------------------------------------------------------------ Rule 90 between consecutive rows
r90 = 0
for tn, X in transforms(A):
    for wrap in (0, 1):
        hits = 0
        for i in range(N - 1):
            a = X[i]
            left = np.roll(a, 1) if wrap else np.concatenate([[0], a[:-1]])
            right = np.roll(a, -1) if wrap else np.concatenate([a[1:], [0]])
            hits += int(((left ^ right) == X[i + 1]).all())
        r90 = max(r90, hits)
out['rule90_rows_following_rule'] = f'{r90} of 14'

# ------------------------------------------------------------------ cyclic shears: clumping vs random
sh = 0
for tn, X in transforms(A):
    for k in range(N):
        sh = max(sh, adj(np.array([np.roll(X[:, j], k * j) for j in range(N)]).T),
                 adj(np.array([np.roll(X[i], k * i) for i in range(N)])))
out['shear_best_adjacency'] = {'best': sh, 'random_grid_max_unsheared': int(na.max())}

# ------------------------------------------------------------------ tap code on black clusters
POLY = 'ABCDEFGHIJLMNOPQRSTUVWXYZ'
taps = []
for tn, X in transforms(A):
    pos = [i for i, v in enumerate(X.ravel()) if v]
    groups, cur = [], 1
    for a, b in zip(pos, pos[1:]):
        if b - a < 3:
            cur += 1
        else:
            groups.append(cur); cur = 1
    groups.append(cur)
    taps.append(''.join(POLY[(groups[i] - 1) * 5 + groups[i + 1] - 1] if max(groups[i], groups[i + 1]) <= 5 else '?'
                        for i in range(0, len(groups) - 1, 2)))
out['tap_code_samples'] = taps[:2]

# ------------------------------------------------------------------ stack the four tiles as bit planes
tiles = {'as_posted': [P['TL'], P['TR'], P['BL'], P['BR']],
         'BR_unflipped_ud': [P['TL'], P['TR'], P['BL'], np.flipud(P['BR'])],
         'BR_unflipped_lr': [P['TL'], P['TR'], P['BL'], np.fliplr(P['BR'])]}
nib_best = 0
for L in tiles.values():
    for perm in itertools.permutations(range(4)):
        V = sum(L[perm[i]] << (3 - i) for i in range(4))
        for X in (V, V.T):
            nib = X.ravel()
            for off in (0, 1):
                by = [int(nib[i]) * 16 + int(nib[i + 1]) for i in range(off, len(nib) - 1, 2)]
                nib_best = max(nib_best, sum(65 <= b <= 90 or 97 <= b <= 122 or b == 32 for b in by) / len(by))
out['bitplane_stack_best_letter_share'] = round(nib_best, 3)

# ------------------------------------------------------------------ Discord snowflakes in the bits
ids = [1532342492630880256, 1532342493469737002, 1532342691122118756, 1532343161375035433]
longest = 0
for tn, X in transforms(A):
    for on, o in ORD:
        s = ''.join(str(X[r][c]) for r, c in o)
        for ss in (s, s.translate(str.maketrans('01', '10'))):
            for p in (format(i, 'b') for i in ids):
                for k in range(len(p), 0, -1):
                    if p[:k] in ss or p[-k:] in ss:
                        longest = max(longest, k); break
out['snowflake_longest_partial_bits'] = longest

json.dump(out, open('results.json', 'w'), indent=1)
print('wrote results.json')
