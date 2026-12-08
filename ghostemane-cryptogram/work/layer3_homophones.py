"""Hidden-channel test 1: does the choice among a letter's homophones carry information?
For each position feature, a G-statistic (sum over letters with >=2 homophones) of
choice vs feature, compared with 2000 shuffles of the choices within each letter.
A designed channel (bits, digits, a Nihilist number stream, ...) has to tie the choice
to something: position, neighbours or a hidden sequence. Writes results/layer3_homophones.json."""
import math, random, json, collections, itertools
from layer3_common import *

pos = [(i, r, c, PT[i], CT[i]) for i, (r, c) in enumerate(SP) if PT[i].isalpha() and len(HOM[PT[i]]) > 1]
FEATS = {
    'row': lambda i, r, c: r, 'column': lambda i, r, c: c,
    'row mod 2': lambda i, r, c: r % 2, 'column mod 2': lambda i, r, c: c % 2,
    'row mod 5': lambda i, r, c: r % 5, 'column mod 5': lambda i, r, c: c % 5,
    'ring': lambda i, r, c: ring(r, c), 'side of ring': lambda i, r, c: side(r, c),
    'spiral index mod 2': lambda i, r, c: i % 2, 'spiral index mod 5': lambda i, r, c: i % 5,
    'previous character': lambda i, r, c: PT[i - 1] if i else '^', 'next character': lambda i, r, c: PT[i + 1] if i < 624 else '$',
    'previous symbol (same letter)': None,  # handled separately: serial dependence
    'word position (after a non-letter)': lambda i, r, c: (not PT[i - 1].isalpha()) if i else True,
    'first half / second half': lambda i, r, c: i >= 312,
}
def gstat(choices, feats):
    tab = collections.Counter(zip(feats, choices)); fc = collections.Counter(feats); cc = collections.Counter(choices); n = len(choices)
    return 2 * sum(o * math.log(o * n / (fc[f] * cc[ch])) for (f, ch), o in tab.items())
by = collections.defaultdict(list)
for i, r, c, L, s in pos: by[L].append((i, r, c, s))
def total(fname, ch):
    g = 0
    for L, occ in by.items():
        if fname == 'previous symbol (same letter)':
            f = ['^'] + ch[L][:-1]
        else:
            f = [FEATS[fname](i, r, c) for i, r, c, s in occ]
        g += gstat(ch[L], f)
    return g
real = {L: [s for *_, s in occ] for L, occ in by.items()}
rng = random.Random(1)
res = []
for fname in FEATS:
    g0 = total(fname, real); null = []
    for _ in range(2000):
        sh = {L: rng.sample(v, len(v)) for L, v in real.items()}
        null.append(total(fname, sh))
    m = sum(null) / len(null); sd = (sum((x - m) ** 2 for x in null) / len(null)) ** .5
    p = (1 + sum(x >= g0 for x in null)) / (1 + len(null))
    res.append({'feature': fname, 'G': round(g0, 1), 'null_mean': round(m, 1), 'null_sd': round(sd, 1), 'z': round((g0 - m) / sd, 2), 'p': round(p, 4)})
    print(f"{fname:36s} G={g0:7.1f} null {m:7.1f}±{sd:5.1f}  z={(g0-m)/sd:5.2f}  p={p:.4f}")
json.dump({'positions': len(pos), 'tests': res}, open(D / 'results/layer3_homophones.json', 'w'), indent=1)
