"""Structure + transform battery for r/Decoders 1ymr158.

Run:  /opt/homebrew/bin/python3.11 -I work/analyze.py   (from the report folder)
Writes results/structure.txt, results/transforms.txt, results/stats.json.
Prints scores and keys only (no raw candidate decryptions).
"""
import json, math, os, random, sys, unicodedata
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CT = open(os.path.join(ROOT, 'results', 'ciphertext.txt')).read().strip()
LET = CT.replace(' ', '')
LOW = LET.lower()
N = len(LOW)
random.seed(1663)

ROWS = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
QW = ''.join(ROWS)                      # keyboard order, 26 letters
ABC = 'abcdefghijklmnopqrstuvwxyz'
POS = {c: (r, i) for r, row in enumerate(ROWS) for i, c in enumerate(row)}
# x-offsets of the staggered rows (in key widths) for physical distance
XOFF = [0.0, 0.25, 0.75]
def xy(c):
    r, i = POS[c]
    return (i + XOFF[r], r)
def dist(a, b):
    (x1, y1), (x2, y2) = xy(a), xy(b)
    return math.hypot(x1 - x2, y1 - y2)
LEFT = set('qwertasdfgzxcvb')
HOMEROW = set(ROWS[1])

out = []
def P(*a):
    out.append(' '.join(str(x) for x in a))

# ---------------------------------------------------------------- case
case = ''.join('U' if c.isupper() else 'l' for c in LET)
slips = [i for i in range(1, N) if case[i] == case[i - 1]]
P('letters:', N, ' (18 before the space, 59 after)')
P('case pattern:', case)
P('case breaks (same case twice in a row) at letter index:', slips,
  '->', [LET[i - 1:i + 1] for i in slips])
P('uppercase letters:', case.count('U'), ' lowercase:', case.count('l'))
P('alternation across the space: Z (upper) | p (lower) -> the space is not counted')
P()

# ---------------------------------------------------------------- segmentation
# keyboard-order successor (row-major QWERTY order, cyclic m->q)
succ = {QW[i]: QW[(i + 1) % 26] for i in range(26)}
seg = []           # list of (kind, start, end) over LOW indices
i = 0
while i < N:
    # keyboard run
    j = i
    while j + 1 < N and succ[LOW[j]] == LOW[j + 1]:
        j += 1
    if j - i + 1 >= 3:
        seg.append(('run', i, j + 1)); i = j + 1; continue
    # doubled letter pair (case-alternated: Aa, Rr ...)
    if i + 1 < N and LOW[i] == LOW[i + 1]:
        seg.append(('double', i, i + 2)); i += 2; continue
    seg.append(('free', i, i + 1)); i += 1
# merge consecutive frees
merged = []
for k in seg:
    if merged and merged[-1][0] == k[0] == 'free':
        merged[-1] = ('free', merged[-1][1], k[2])
    else:
        merged.append(k)
seg = merged
P('segments (kind, letters):')
cnt = Counter()
for kind, a, b in seg:
    P(f'  {kind:7s} {LET[a:b]}')
    cnt[kind] += b - a
P('letters by kind:', dict(cnt))
P()

# interleaved qwerty inside "LpQmWnErTy..."
P('note: "QmWn" interleaves q,w (start of the top row) with m,n (end of the bottom row, right to left)')
P('note: "pWeRtY" = p + "werty"; the tail is the whole keyboard in order: ertyuiop asdfghjkl zxcvbnm qwertyuiop')
P()

# ---------------------------------------------------------------- run test vs controls
def longest_kbd_letters(s, minlen=3):
    tot = 0; i = 0; n = len(s)
    while i < n:
        j = i
        while j + 1 < n and succ[s[j]] == s[j + 1]:
            j += 1
        if j - i + 1 >= minlen:
            tot += j - i + 1
        i = j + 1
    return tot
obs_run = longest_kbd_letters(LOW)
rand = [longest_kbd_letters(''.join(random.choice(ABC) for _ in range(N))) for _ in range(20000)]
shuf = []
L = list(LOW)
for _ in range(20000):
    random.shuffle(L); shuf.append(longest_kbd_letters(''.join(L)))
P(f'letters inside keyboard-order runs of >=3: observed {obs_run}/{N};'
  f' uniform random 77 letters: mean {sum(rand)/len(rand):.2f}, max {max(rand)} (20,000 trials);'
  f' same letters shuffled: mean {sum(shuf)/len(shuf):.2f}, max {max(shuf)}')

# English/Spanish reference: how often keyboard runs occur in real text
def corpus_letters(path, nwords=4000, col=0):
    ws = []
    for line in open(path, encoding='utf-8', errors='ignore'):
        parts = line.split()
        if parts:
            w = unicodedata.normalize('NFD', parts[0].lower())
            w = ''.join(ch for ch in w if not unicodedata.combining(ch))
            if w and all('a' <= ch <= 'z' for ch in w):
                ws.append(w)
        if len(ws) >= nwords:
            break
    return ws
EN = corpus_letters(os.path.join(HERE, 'count_1w_top50k.txt'), 30000)
ES = corpus_letters(os.path.join(ROOT, 'src', 'wordlists', 'es_50k.txt'), 30000)
for name, ws in (('English', EN), ('Spanish', ES)):
    # random "sentences" of 77 letters drawn from the top 2000 words, Zipf-ish weights
    top = ws[:2000]
    wts = [1 / (k + 1) for k in range(len(top))]
    vals = []
    for _ in range(5000):
        s = ''
        while len(s) < N:
            s += random.choices(top, wts)[0]
        vals.append(longest_kbd_letters(s[:N]))
    P(f'  {name} word salad (77 letters, 5000 samples): mean {sum(vals)/len(vals):.2f}, max {max(vals)}')
P()

# ---------------------------------------------------------------- doubles
dbl = sum(1 for i in range(N - 1) if LOW[i] == LOW[i + 1])
rd = [sum(1 for i in range(N - 1) if s[i] == s[i + 1]) for s in
      (''.join(random.sample(LOW, N)) for _ in range(20000))]
P(f'adjacent doubled letters: observed {dbl}; same letters shuffled mean {sum(rd)/len(rd):.2f}, '
  f'max {max(rd)}, P(>= obs) = {sum(1 for v in rd if v >= dbl)/len(rd):.5f}')
P()

# ---------------------------------------------------------------- IC
def ic(s):
    c = Counter(s); n = len(s)
    return sum(v * (v - 1) for v in c.values()) / (n * (n - 1)) if n > 1 else 0
free = ''.join(LOW[a:b] for k, a, b in seg if k == 'free')
P(f'IC all letters {ic(LOW):.4f}; IC "free" letters ({len(free)}) {ic(free):.4f};'
  f' English ~0.066, Spanish ~0.077, random 0.0385')
P('distinct letters used:', len(set(LOW)), '(all 26)' if len(set(LOW)) == 26 else '')
P()

# ---------------------------------------------------------------- keyboard geometry of free part
def geo(s):
    pairs = [(a, b) for a, b in zip(s, s[1:]) if a != b]
    if not pairs: return None
    d = sum(dist(a, b) for a, b in pairs) / len(pairs)
    alt = sum((a in LEFT) != (b in LEFT) for a, b in pairs) / len(pairs)
    home = sum(c in HOMEROW for c in s) / len(s)
    return d, alt, home
free_chunks = [LOW[a:b] for k, a, b in seg if k == 'free']
P('free chunks:', free_chunks)
g = geo(free)
P(f'free letters: mean key distance {g[0]:.2f} keys, hand alternation {g[1]:.2f}, home-row share {g[2]:.2f}')
P()

open(os.path.join(ROOT, 'results', 'structure.txt'), 'w').write('\n'.join(out) + '\n')

# ================================================================ transform battery
def load_dict(ws, nmax=30000):
    return set(w for w in ws[:nmax] if len(w) >= 4)
DEN, DES = load_dict(EN), load_dict(ES)
MAXW = 12
def coverage(s, D):
    """max letters covered by non-overlapping dictionary words (len>=4)"""
    n = len(s); best = [0] * (n + 1)
    for i in range(n - 1, -1, -1):
        b = best[i + 1]
        for L_ in range(4, min(MAXW, n - i) + 1):
            if s[i:i + L_] in D:
                b = max(b, L_ + best[i + L_])
        best[i] = b
    return best[0]

def shift_row(c, k):
    r, i = POS[c]; row = ROWS[r]
    return row[(i + k) % len(row)]
def shift_col(c, k):
    r, i = POS[c]; r2 = (r + k) % 3
    row = ROWS[r2]
    return row[min(i, len(row) - 1)]
def mirror(c):
    r, i = POS[c]; row = ROWS[r]
    return row[len(row) - 1 - i]
def vig(s, key, sign=-1):
    return ''.join(ABC[(ABC.index(c) + sign * ABC.index(key[i % len(key)])) % 26] for i, c in enumerate(s))

T = {}
def add(name, f):
    T[name] = f
add('identity', lambda s: s)
add('reversed', lambda s: s[::-1])
for k in range(1, 26):
    add(f'Caesar -{k}', lambda s, k=k: ''.join(ABC[(ABC.index(c) - k) % 26] for c in s))
add('Atbash', lambda s: ''.join(ABC[25 - ABC.index(c)] for c in s))
add('keyboard one key left', lambda s: ''.join(shift_row(c, -1) for c in s))
add('keyboard one key right', lambda s: ''.join(shift_row(c, 1) for c in s))
add('keyboard two keys left', lambda s: ''.join(shift_row(c, -2) for c in s))
add('keyboard two keys right', lambda s: ''.join(shift_row(c, 2) for c in s))
add('keyboard one row up', lambda s: ''.join(shift_col(c, -1) for c in s))
add('keyboard one row down', lambda s: ''.join(shift_col(c, 1) for c in s))
add('keyboard row mirror', lambda s: ''.join(mirror(c) for c in s))
add('QWERTY->ABC (q=a, w=b ...)', lambda s: ''.join(ABC[QW.index(c)] for c in s))
add('ABC->QWERTY (a=q, b=w ...)', lambda s: ''.join(QW[ABC.index(c)] for c in s))
for key in ('qwerty', 'keyboard', 'decoders', 'asdfghjkl', 'secret', 'clave', 'hola'):
    add(f'Vigenere -{key}', lambda s, key=key: vig(s, key, -1))
    add(f'Beaufort {key}', lambda s, key=key: ''.join(ABC[(ABC.index(key[i % len(key)]) - ABC.index(c)) % 26] for i, c in enumerate(s)))

UP = ''.join(c for c in LET if c.isupper()).lower()
LO = ''.join(c for c in LET if c.islower())
NODBL = ''.join(LOW[a:b] if k != 'double' else LOW[a] for k, a, b in seg)
LAYERS = {
    'all 77 letters': LOW,
    'free letters only (runs and doubles removed)': free,
    'doubles collapsed': NODBL,
    'uppercase letters': UP,
    'lowercase letters': LO,
    'even positions': LOW[0::2],
    'odd positions': LOW[1::2],
    'part before the space': LOW[:18],
}

rows = []
for lname, layer in LAYERS.items():
    # shuffled control: same layer letters shuffled, identity transform
    ctrl = []
    for _ in range(300):
        sh = ''.join(random.sample(layer, len(layer)))
        ctrl.append(max(coverage(sh, DEN), coverage(sh, DES)))
    ctrl.sort()
    c95 = ctrl[int(0.95 * len(ctrl))]
    best = (-1, None, None)
    res = []
    for tname, f in T.items():
        y = f(layer)
        ce, cs = coverage(y, DEN), coverage(y, DES)
        res.append((max(ce, cs), tname, ce, cs))
    res.sort(reverse=True)
    # transform-max control: best over all transforms for shuffled inputs
    tmax = []
    for _ in range(40):
        sh = ''.join(random.sample(layer, len(layer)))
        tmax.append(max(max(coverage(f(sh), DEN), coverage(f(sh), DES)) for f in T.values()))
    tmax.sort()
    rows.append({'layer': lname, 'n': len(layer), 'top': res[:5],
                 'identity': [r for r in res if r[1] == 'identity'][0],
                 'ctrl_identity_95': c95, 'ctrl_bestof_transforms_mean': sum(tmax) / len(tmax),
                 'ctrl_bestof_transforms_max': tmax[-1]})

tl = ['Dictionary coverage: max letters covered by non-overlapping words of 4+ letters',
      '(top-30k English from Norvig count_1w, top-30k Spanish from hermitdave es_50k).',
      'Control A: the same layer shuffled (identity, 95th percentile of 300).',
      'Control B: best over all %d transforms for a shuffled layer (40 trials).' % len(T), '']
for r in rows:
    tl.append(f"{r['layer']} (n={r['n']}): identity {r['identity'][0]} | "
              f"control A 95% {r['ctrl_identity_95']} | control B mean {r['ctrl_bestof_transforms_mean']:.1f} max {r['ctrl_bestof_transforms_max']}")
    for sc, tname, ce, cs in r['top']:
        tl.append(f'    {sc:3d}  ({ce:2d} en / {cs:2d} es)  {tname}')
    tl.append('')
open(os.path.join(ROOT, 'results', 'transforms.txt'), 'w').write('\n'.join(tl) + '\n')

stats = {'letters': N, 'case_breaks': slips, 'segments': [(k, LET[a:b]) for k, a, b in seg],
         'letters_by_kind': dict(cnt), 'kbd_run_letters': obs_run,
         'kbd_run_letters_random_max': max(rand), 'kbd_run_letters_shuffled_max': max(shuf),
         'doubles': dbl, 'doubles_shuffled_max': max(rd),
         'ic_all': ic(LOW), 'ic_free': ic(free), 'free': free, 'free_geo': g,
         'n_transforms': len(T), 'transform_rows': [{k: v for k, v in r.items()} for r in rows],
         'letter_counts': dict(Counter(LOW))}
json.dump(stats, open(os.path.join(ROOT, 'results', 'stats.json'), 'w'), indent=1)
print('\n'.join(out))
print('\n'.join(tl))
