"""Reproduce the decipherment of the GC6B94X colour grid.

Run with:  /opt/homebrew/bin/python3.11 work/solve.py      (from the geocache-colour-grid folder)

Steps
 1. read the 10x12 grid straight from the cache page's PNG (20 px cells, 7 flat colours)
 2. adjacency statistics: horizontal vs vertical mutual information against shuffle nulls
 3. long repeated runs in the row-by-row reading
 4. segment the colour string into number words with one consistent letter->colour key
 5. dictionary search for the 9-cell preamble under that key
Writes work/solution.json (used by build_report.py).
"""
import json, math, random, os, sys
from collections import Counter
from PIL import Image
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# --- 1. transcription -------------------------------------------------------
NAMES = {(255, 0, 0): 'R', (255, 192, 0): 'O', (255, 255, 0): 'Y', (0, 176, 80): 'G',
         (0, 112, 192): 'B', (112, 48, 160): 'P', (255, 255, 255): 'W'}
a = np.asarray(Image.open(os.path.join(ROOT, 'grid_original.png')).convert('RGB')).astype(int)
H, W = 12, 10
grid = []
for r in range(H):
    row = ''
    for c in range(W):
        cell = a[1 + r * 20 + 2:1 + r * 20 + 18, 1 + c * 20 + 2:1 + c * 20 + 18].reshape(-1, 3)
        colours = set(map(tuple, cell))
        assert len(colours) == 1, (r, c, colours)
        row += NAMES[tuple(cell[0])]
    grid.append(row)
S = ''.join(grid)
print('grid (R red, O orange, Y yellow, G green, B blue, P purple, W white):')
for row in grid:
    print('  ', ' '.join(row))
print('counts', dict(Counter(S).most_common()))

# --- 2. adjacency statistics -----------------------------------------------
def mi(pairs):
    n = len(pairs); pc = Counter(pairs)
    a_ = Counter(p[0] for p in pairs); b_ = Counter(p[1] for p in pairs)
    return sum(v / n * math.log2((v / n) / ((a_[x] / n) * (b_[y] / n))) for (x, y), v in pc.items())
hp = lambda g: [(g[r][c], g[r][c + 1]) for r in range(H) for c in range(W - 1)]
vp = lambda g: [(g[r][c], g[r + 1][c]) for r in range(H - 1) for c in range(W)]
random.seed(2)
def col_shuffle():
    cols = [[grid[r][c] for r in range(H)] for c in range(W)]
    for col in cols: random.shuffle(col)
    return [''.join(cols[c][r] for c in range(W)) for r in range(H)]
obs_h, obs_v = mi(hp(grid)), mi(vp(grid))
null = [col_shuffle() for _ in range(3000)]
nh = sorted(mi(hp(g)) for g in null); nv = sorted(mi(vp(g)) for g in null)
p_h = sum(x >= obs_h for x in nh) / len(nh); p_v = sum(x >= obs_v for x in nv) / len(nv)
print(f'horizontal MI {obs_h:.3f} (null median {nh[1500]:.3f}, 99% {nh[2970]:.3f}, p={p_h:.4f})')
print(f'vertical   MI {obs_v:.3f} (null median {nv[1500]:.3f}, 99% {nv[2970]:.3f}, p={p_v:.4f})')
same_h = Counter(a_ for a_, b_ in hp(grid) if a_ == b_)
same_v = Counter(a_ for a_, b_ in vp(grid) if a_ == b_)
print('horizontal same-colour pairs', dict(same_h), ' vertical', dict(same_v))

# --- 3. repeats ------------------------------------------------------------
repeats = []
for L in range(12, 5, -1):
    pos = {}
    for i in range(len(S) - L + 1):
        pos.setdefault(S[i:i + L], []).append(i)
    for k, v in pos.items():
        if len(v) > 1 and not any(k in r['run'] for r in repeats):
            repeats.append({'run': k, 'starts': v})
print('repeated runs (len>=6):', repeats)
random.seed(3)
longest = Counter()
for _ in range(500):
    l = list(S); random.shuffle(l); t = ''.join(l); m = 0
    for L in range(5, 13):
        if len({t[i:i + L] for i in range(len(t) - L + 1)}) < len(t) - L + 1: m = L
    longest[m] += 1
print('longest repeat in 500 shuffles:', dict(longest))

# --- 4. number-word segmentation -------------------------------------------
VOCAB = ("ZERO OH ONE TWO THREE FOUR FIVE SIX SEVEN EIGHT NINE TEN ELEVEN TWELVE THIRTEEN FOURTEEN FIFTEEN "
         "SIXTEEN SEVENTEEN EIGHTEEN NINETEEN TWENTY THIRTY FORTY FOURTY FIFTY SIXTY SEVENTY EIGHTY NINETY "
         "HUNDRED THOUSAND NORTH WEST EAST SOUTH POINT DOT DECIMAL DEGREES DEGREE MINUTES MINUTE AND").split()
def segment(start, vocab):
    sols = []
    def dfs(pos, m, words):
        if pos == len(S):
            sols.append((list(words), dict(m))); return
        for w in vocab:
            if pos + len(w) > len(S): continue
            added = []; ok = True
            for i, ch in enumerate(w):
                c = S[pos + i]
                if ch in m:
                    if m[ch] != c: ok = False; break
                else:
                    m[ch] = c; added.append(ch)
            if ok:
                words.append(w); dfs(pos + len(w), m, words); words.pop()
            for ch in added: del m[ch]
    dfs(start, {}, [])
    return sols
full = {}
for start in range(0, 30):
    sols = segment(start, VOCAB)
    if sols:
        full[start] = sols
first = min(full)
print(f'first start position with a complete number-word segmentation: {first}')
for words, m in full[first]:
    print('   ', ' '.join(words))
words, key = [s for s in full[first] if 'WEST' in s[0]][0]

# --- 5. preamble ------------------------------------------------------------
pre = S[:first]
l2c = dict(key)
dict_words = set()
for w in open('/usr/share/dict/words'):
    w = w.strip()
    if w.isalpha() and w.islower() and len(w) == len(pre):
        dict_words.add(w.upper())
def fits(w):
    m = {}
    for ch, c in zip(w, pre):
        want = l2c.get(ch, m.get(ch))
        if want is None: m[ch] = c
        elif want != c: return False
    return True
pre_hits = sorted(w for w in dict_words if fits(w))
print(f'preamble {pre}: single dictionary words that fit:', pre_hits)
preamble = 'CLOCKWISE'
for ch, c in zip(preamble, pre):
    l2c.setdefault(ch, c)

plain_words = [preamble] + words
plain = ''.join(plain_words)
assert len(plain) == 120 and all(l2c[ch] == c for ch, c in zip(plain, S))
groups = {c: ''.join(sorted(l for l, cc in l2c.items() if cc == c)) for c in 'ROYGBPW'}
print('key:', groups, ' unattested:', ''.join(sorted(set('ABCDEFGHIJKLMNOPQRSTUVWXYZ') - set(l2c))))
lat = 52 + 20.140 / 60; lon = -(1 + 55.839 / 60)
print('plaintext:', ' '.join(plain_words))
print(f'=> N 52° 20.140  W 001° 55.839   ({lat:.6f}, {lon:.6f})')

json.dump({'grid': grid, 'words': plain_words, 'key': groups,
           'stats': {'h_mi': obs_h, 'h_null_median': nh[1500], 'h_null_99': nh[2970], 'h_p': p_h,
                     'v_mi': obs_v, 'v_null_median': nv[1500], 'v_p': p_v,
                     'same_h': dict(same_h), 'same_v': dict(same_v),
                     'repeats': repeats, 'shuffle_longest': dict(longest)},
           'segmentations': [' '.join(w) for w, _ in full[first]],
           'preamble_hits': pre_hits,
           'lat': lat, 'lon': lon},
          open(os.path.join(HERE, 'solution.json'), 'w'), indent=1)
