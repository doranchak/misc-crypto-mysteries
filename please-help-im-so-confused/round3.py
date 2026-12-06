"""Round 3: does "32 80 80 40 10" = 5-cube f-vector unlock the grid?

Tests
  1. f-vector check: 5-cube {4,3,3,3} and the other polytopes in play.
  2. 5-cube point sets inside the black cells: the largest k such that
     some x0 + sum(b_i * v_i), b in {0,1}^k, lands only on black cells
     (2^k distinct cells, plane and torus), against random grids.
  3. 5-bit readings (45 symbols): A1Z26, Gray-decoded A1Z26, ITA2/Baudot
     letters, over 8 orientations x 4 scan orders x 2 bit orders x invert,
     scored with English letter frequencies, against random grids.
  4. Life on the colour-inverted grid (white = alive).

Run: /opt/homebrew/bin/python3.11 round3.py  -> results_round3.json
"""
import json
import math
from math import comb

import numpy as np
from scipy.signal import convolve2d

G = json.load(open('grids.json'))['grids']['TL']
A = np.array([[int(c) for c in r] for r in G])
N = 15
rng = np.random.default_rng(3)
out = {}

# ------------------------------------------------------------------ 1. f-vectors
def cube_f(n):
    return [comb(n, k) * 2 ** (n - k) for k in range(n)]

out['f_vectors'] = {
    '5-cube {4,3,3,3}': cube_f(5),
    '5-orthoplex {3,3,3,4}': cube_f(5)[::-1],
    '24-cell {3,4,3} (server icon)': [24, 96, 96, 24],
    'small stellated dodecahedron {5/2,5}': [12, 30, 12],
    'great stellated dodecahedron {5/2,3}': [20, 30, 12],
    'clue': [32, 80, 80, 40, 10],
}
assert cube_f(5) == [32, 80, 80, 40, 10]

# ------------------------------------------------------------------ 2. k-cubes in the black cells
VEC_PLANE = [(dy, dx) for dy in range(-14, 15) for dx in range(-14, 15) if (dy, dx) > (0, 0)]
VEC_TORUS = [(dy, dx) for dy in range(N) for dx in range(N)
             if (dy, dx) != (0, 0) and (dy, dx) < ((-dy) % N, (-dx) % N)]


def max_cube(M, torus):
    """Largest k with a k-cube image (2^k distinct black cells); count of maximal ones."""
    VEC = VEC_TORUS if torus else VEC_PLANE
    blacks = [tuple(int(v) for v in p) for p in np.argwhere(M == 1)]
    B = set(blacks)
    best, count, example = 0, 0, None

    def shift(S, v):
        if torus:
            return [((y + v[0]) % N, (x + v[1]) % N) for y, x in S]
        return [(y + v[0], x + v[1]) for y, x in S]

    def grow(S, vs, start):
        nonlocal best, count, example
        k = len(vs)
        if k > best:
            best, count, example = k, 0, (S[0], list(vs))
        if k == best:
            count += 1
        for i in range(start, len(VEC)):
            T = shift(S, VEC[i])
            if all(p in B for p in T):
                U = S + T
                if len(set(U)) == len(U):
                    grow(U, vs + [VEC[i]], i + 1)

    for b in blacks:
        grow([b], [], 0)
    return best, count, example


res = {}
for torus in (False, True):
    k, c, ex = max_cube(A, torus)
    null = []
    for _ in range(40):
        R = np.zeros(N * N, int); R[rng.choice(N * N, int(A.sum()), replace=False)] = 1
        null.append(max_cube(R.reshape(N, N), torus)[:2])
    res['torus' if torus else 'plane'] = {
        'grid_max_k': k, 'grid_count_at_max': c,
        'grid_example': {'origin': [int(v) for v in ex[0]], 'vectors': ex[1]} if ex else None,
        'random_max_k': sorted(n[0] for n in null),
        'random_share_with_5cube': sum(n[0] >= 5 for n in null) / len(null),
    }
out['cube_point_sets'] = res

# ------------------------------------------------------------------ 3. 5-bit readings
EN = dict(zip('ETAOINSHRDLCUMWFGYPBVKJXQZ',
              [12.7, 9.1, 8.2, 7.5, 7.0, 6.7, 6.3, 6.1, 6.0, 4.3, 4.0, 2.8, 2.8, 2.4, 2.4, 2.2, 2.0, 2.0,
               1.9, 1.5, 1.0, .8, .15, .15, .1, .07]))
LOGP = {c: math.log(p / 100) for c, p in EN.items()}
# ITA2 letters shift, bit order b1..b5 written left to right (LSB first in the usual tables)
ITA2 = {0b00011: 'A', 0b11001: 'B', 0b01110: 'C', 0b01001: 'D', 0b00001: 'E', 0b01101: 'F',
        0b11010: 'G', 0b10100: 'H', 0b00110: 'I', 0b01011: 'J', 0b01111: 'K', 0b10010: 'L',
        0b11100: 'M', 0b01100: 'N', 0b11000: 'O', 0b10110: 'P', 0b10111: 'Q', 0b01010: 'R',
        0b00101: 'S', 0b10000: 'T', 0b00111: 'U', 0b11110: 'V', 0b10011: 'W', 0b11101: 'X',
        0b10101: 'Y', 0b10001: 'Z', 0b00100: ' ', 0b00000: '', 0b01000: '\n', 0b00010: '\n',
        0b11011: '#', 0b11111: ''}


def gray_dec(g):
    b = 0
    while g:
        b ^= g; g >>= 1
    return b


def scans(M):
    for k in range(4):
        for R in (np.rot90(M, k), np.rot90(M, k).T):
            yield ''.join(map(str, R.flatten()))                                    # rows
            yield ''.join(''.join(map(str, r if i % 2 == 0 else r[::-1])) for i, r in enumerate(R))  # snake
            # 5x5 blocks, block-major
            yield ''.join(''.join(map(str, R[by:by + 5, bx:bx + 5].flatten())) for by in (0, 5, 10) for bx in (0, 5, 10))
            yield ''.join(''.join(map(str, R[by:by + 5, bx:bx + 5].T.flatten())) for by in (0, 5, 10) for bx in (0, 5, 10))


def readings(M):
    for s in scans(M):
        for inv in (0, 1):
            t = s if not inv else ''.join('1' if c == '0' else '0' for c in s)
            for rev in (0, 1):
                vals = [int(t[i:i + 5][::-1] if rev else t[i:i + 5], 2) for i in range(0, 225, 5)]
                yield 'a1z26', ''.join(chr(64 + v) if 1 <= v <= 26 else '.' for v in vals)
                yield 'gray', ''.join(chr(64 + gray_dec(v)) if 1 <= gray_dec(v) <= 26 else '.' for v in vals)
                yield 'ita2', ''.join(ITA2.get(v, '.').replace('\n', '.').replace('#', '.') for v in vals)


def score(txt):
    L = [c for c in txt if c.isalpha()]
    if len(L) < 15:
        return -99
    return sum(LOGP[c] for c in L) / len(L) + math.log(len(L) / max(1, len(txt)))


def best_by_code(M):
    b = {}
    for code, txt in readings(M):
        s = score(txt)
        if s > b.get(code, (-1e9, ''))[0]:
            b[code] = (s, txt)
    return b


gb = best_by_code(A)
null = {c: [] for c in gb}
for _ in range(60):
    R = np.zeros(N * N, int); R[rng.choice(N * N, int(A.sum()), replace=False)] = 1
    for c, (s, _t) in best_by_code(R.reshape(N, N)).items():
        null[c].append(s)
out['five_bit'] = {c: {'grid_best_score': round(gb[c][0], 3),
                       'random_mean': round(float(np.mean(null[c])), 3),
                       'random_sd': round(float(np.std(null[c])), 3),
                       'random_share_at_or_above': sum(s >= gb[c][0] for s in null[c]) / len(null[c])}
                   for c in gb}
# English plaintext in each code, to show the density mismatch
SAMPLE = 'THE QUICK BROWN FOX JUMPS OVER THE LAZY DOG AND THE CYCLE OF LIFE GOES ON'
inv_ita2 = {v: k for k, v in ITA2.items() if v and v not in '\n#'}
dens = {'a1z26': np.mean([bin(ord(c) - 64).count('1') / 5 for c in SAMPLE if c != ' ']),
        'ita2': np.mean([bin(inv_ita2[c]).count('1') / 5 for c in SAMPLE])}
out['five_bit']['_density'] = {'grid_ones_share': round(A.mean(), 3),
                               **{f'english_in_{k}': round(float(v), 3) for k, v in dens.items()}}

# ------------------------------------------------------------------ 4. Life on the inverted grid
K = np.ones((3, 3), int); K[1, 1] = 0


def life_run(M0, board, gens=2000):
    if board == 'plane':
        M = np.zeros((N + 300, N + 300), int); M[150:150 + N, 150:150 + N] = M0
    else:
        M = M0.copy()
    seen = {M.tobytes(): 0}
    for g in range(1, gens):
        if board == 'torus':
            n = sum(np.roll(np.roll(M, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0))
        else:
            n = convolve2d(M, K, mode='same')
        M = np.where(M == 1, (n == 2) | (n == 3), n == 3).astype(int)
        if M.sum() == 0:
            return {'fate': 'dies', 'generation': g}
        k = M.tobytes()
        if k in seen:
            return {'fate': 'settles', 'generation': seen[k], 'period': g - seen[k], 'final_pop': int(M.sum())}
        seen[k] = g
    return {'fate': 'running', 'pop': int(M.sum())}


out['life_inverted'] = {b: life_run(1 - A, b) for b in ('plane', 'torus', 'dead')}

json.dump(out, open('results_round3.json', 'w'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
print(json.dumps({k: v for k, v in out.items()}, indent=1, default=str)[:6000])
