"""Quantitative tests of specific claims collected from email/Drive/web -> results/leadtests.json"""
import sys, os, json, random, re, csv, collections, itertools, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
import lm
random.seed(1969)
R = ROWS; res = {}
DL = os.environ.get('Z18DL', '/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/c574ee36-6217-4469-9c1e-2b22a88d9191/scratchpad/dl')
# ---------------------------------------------------------------- S01: columns of row 24 with a same-column source above
def ncols(row): return sum(1 for c in range(17) if any(R[r][c] == row[c] for r in range(23)))
obs = ncols(R[23])
letters = re.sub('[^A-Z]', '', open(os.path.join(HERE, '..', '..', 'zodiac-z32-cipher', 'data', 'zodiac-letters-combined.txt')).read().upper())
grams = {BODY_P[i:i+12] for i in range(len(BODY_P) - 11)}
mask = [True] * len(letters)
for i in range(len(letters) - 11):
    if letters[i:i+12] in grams:
        for k in range(i, i + 12): mask[k] = False
letters = ''.join(c if k else '#' for c, k in zip(letters, mask))
gen = collections.Counter(); unif = collections.Counter(); n = 0
while n < 100000:
    j = random.randrange(len(letters) - 17); pt = letters[j:j+17]
    if any(ch not in HOMS for ch in pt): continue
    n += 1
    gen[ncols(''.join(random.choice(HOMS[ch]) for ch in pt))] += 1
    unif[ncols(''.join(random.choice(SYMS) for _ in range(17)))] += 1
res['S01'] = {'obs': obs, 'cols': [c + 1 for c in range(17) if any(R[r][c] == R[23][c] for r in range(23))],
              'p_genuine': sum(v for k, v in gen.items() if k >= obs) / n, 'p_uniform': sum(v for k, v in unif.items() if k >= obs) / n,
              'genuine_rows': {r + 1: sum(1 for c in range(17) if any(R[q][c] == R[r][c] for q in range(r))) for r in (16, 17, 18, 19, 20, 21, 22)},
              'dist_genuine': dict(sorted(gen.items())), 'dist_uniform': dict(sorted(unif.items()))}
print('S01', {k: v for k, v in res['S01'].items() if not k.startswith('dist')})
# ---------------------------------------------------------------- S02/H05: repeated n-grams
rep = {}
for L in (3, 4, 5):
    cnt = collections.Counter(C[i:i+L] for i in range(408 - L + 1))
    reps = []
    for g, k in cnt.items():
        if k > 1:
            pos = [i + 1 for i in range(408 - L + 1) if C[i:i+L] == g]
            reps.append({'g': g, 'pos': pos, 'pt': [P[p-1:p-1+L] for p in pos], 'in_last18': any(p + L - 1 >= 391 for p in pos)})
    rep[L] = reps
res['ngrams'] = {L: {'n': len(v), 'n_last18': sum(x['in_last18'] for x in v), 'items': v} for L, v in rep.items()}
print('ngrams', {L: (d['n'], d['n_last18']) for L, d in res['ngrams'].items()}); print([ (x['g'], x['pos'], x['pt']) for x in rep[4]])
# ---------------------------------------------------------------- H07: drop-up vs pull-down - cycle status of the source cells
CYC = {'E': 'ZpW+6NE', 'I': '9PUk', 'T': 'HI5L', 'N': 'O^D(', 'O': 'X!Td', 'R': 'tr\\', 'H': 'M)', 'F': 'JQ', 'D': 'fz'}
cyc = [None] * 408; last = {}
for i, s in enumerate(C):
    L = KEY[s]
    if L in CYC:
        if L in last: c = CYC[L]; cyc[i] = s == c[(c.index(last[L]) + 1) % len(c)]
        last[L] = s
srcs = [(11, 6), (11, 7), (10, 8), (9, 9), (8, 10), (8, 11), (8, 12), (8, 17), (3, 5), (3, 6), (3, 7), (13, 12), (13, 13), (9, 15), (9, 16), (16, 4), (16, 16)]
res['H07'] = [{'row': r, 'col': c, 'sym': C[(r-1)*17+c-1], 'letter': P[(r-1)*17+c-1], 'cycle_ok': cyc[(r-1)*17+c-1], 'single_homophone': len(HOMS[KEY[C[(r-1)*17+c-1]]]) == 1} for r, c in srcs]
print('H07', [(x['row'], x['col'], x['letter'], x['cycle_ok'], x['single_homophone']) for x in res['H07']])
# ---------------------------------------------------------------- name lists
male = collections.Counter(); female = collections.Counter()
with open(os.path.join(DL, 'ssa', 'baby-names.csv')) as f:
    rd = csv.reader(f); hdr = next(rd)
    for row in rd:
        d = dict(zip(hdr, row))
        try: y = int(d.get('year', 0))
        except: continue
        if 1900 <= y <= 1950:
            nm = re.sub('[^A-Z]', '', d['name'].upper()); pct = float(d.get('percent', 0) or 0)
            (male if d.get('sex', '').lower().startswith('b') else female)[nm] += pct
firsts = [n for n, _ in male.most_common(1500)] + [n for n, _ in female.most_common(500)]
lasts = []
with open(os.path.join(DL, 'census', 'Names_2010Census.csv')) as f:
    rd = csv.reader(f); hdr = next(rd)
    for row in rd:
        nm = re.sub('[^A-Z]', '', row[0].upper())
        if nm and nm != 'ALLOTHERNAMES': lasts.append(nm)
        if len(lasts) >= 20000: break
print('names', len(firsts), len(lasts))
sig = lambda s: tuple(sorted(collections.Counter(s).values(), reverse=True))
# ---------------------------------------------------------------- H41: 13-letter residue signature (MARVLN MERRILL)
resid = ''.join(c for c in LASTP if c != 'E')
target_sig = sig(resid)
fl = collections.Counter(); hits = []
pairs = 0
for f in firsts[:1000]:
    for l in lasts[:10000]:
        if len(f) + len(l) != 13: continue
        pairs += 1
        if sig(f + l) == target_sig: hits.append(f + ' ' + l)
res['H41'] = {'residue': resid, 'signature': target_sig, 'pairs_13': pairs, 'n_fit': len(hits), 'examples': random.sample(hits, min(12, len(hits))),
              'marvin_merrill_sig': sig('MARVINMERRILL'), 'marvln_sig': sig('MARVLNMERRILL')}
print('H41', res['H41']['n_fit'], 'of', pairs, res['H41']['examples'][:6], res['H41']['marvin_merrill_sig'])
# ---------------------------------------------------------------- matching tests (Polito primes, Kaczynski shifts)
def matchable(src, dst, allowed):
    """perfect matching between letters of src and dst with (dst - src) mod 26 in allowed"""
    if len(src) != len(dst): return False
    n = len(src); adj = [[j for j in range(n) if (ord(dst[j]) - ord(src[i])) % 26 in allowed] for i in range(n)]
    mt = [-1] * n
    def aug(i, seen):
        for j in adj[i]:
            if j in seen: continue
            seen.add(j)
            if mt[j] < 0 or aug(mt[j], seen): mt[j] = i; return True
        return False
    return all(aug(i, set()) for i in range(n))
PR = {1, 2, 3, 5, 7, 11, 13, 17, 19, 23}
KZ = {0, 3, 6, 9, 17, 20, 23}
assert matchable(LASTP, 'MRARTHURLEIGHALLEN', PR) and matchable(LASTP, 'THEODOREJKACZYNSKI', KZ)
def sample_names(k, fmt):
    out = []
    while len(out) < k:
        f, l = random.choice(firsts[:1000]), random.choice(lasts[:10000])
        m = random.choice('ABCDEFGHIJKLMNOPRSTW')
        s = fmt(f, m, l)
        if len(s) == 18: out.append(s)
    return out
mr = sample_names(4000, lambda f, m, l: 'MR' + f + l)
fml = sample_names(4000, lambda f, m, l: f + m + l)
res['H33'] = {'allowed': sorted(PR), 'n': len(mr), 'frac': sum(matchable(LASTP, s, PR) for s in mr) / len(mr),
              'frac_fml': sum(matchable(LASTP, s, PR) for s in fml) / len(fml)}
res['H32'] = {'allowed': sorted(KZ), 'n': len(fml), 'frac': sum(matchable(LASTP, s, KZ) for s in fml) / len(fml)}
ex33 = [s for s in mr if matchable(LASTP, s, PR)][:8]; ex32 = [s for s in fml if matchable(LASTP, s, KZ)][:8]
res['H33']['examples'] = ex33; res['H32']['examples'] = ex32
print('H33', res['H33']); print('H32', res['H32'])
# ---------------------------------------------------------------- H40: columnar-transposition keys mapping the symbol repeats onto a name's repeats
words = []
for p in (lm.os.path.join(lm.SCR, '..', '..', 'f8495951-0784-49cc-8ee1-c3fe4f3f13d8', 'scratchpad', 'count_1w.txt'),
          '/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/f8495951-0784-49cc-8ee1-c3fe4f3f13d8/scratchpad/count_1w.txt'):
    if os.path.exists(p):
        words = [l.split('\t')[0].upper() for l in open(p)]
        break
words = [w for w in words if re.fullmatch('[A-Z]{2,18}', w)]
def colperm(key):
    order = sorted(range(len(key)), key=lambda i: (key[i], i))
    return [i for c in order for i in range(c, 18, len(key))]       # read columns in key order
perms = set()
for w in words:
    p = tuple(colperm(w)); perms.add(p)
    inv = [0] * 18
    for a, b in enumerate(p): inv[b] = a
    perms.add(tuple(inv))
perms = list(perms)
symcls = [LAST.index(s) for s in LAST]
def pairsets(seq):
    d = collections.defaultdict(list)
    for i, x in enumerate(seq): d[x].append(i)
    return tuple(sorted(tuple(v) for v in d.values() if len(v) > 1))
PAIRCOUNT = collections.Counter(pairsets([symcls[i] for i in p]) for p in perms)
def nkeys(name):
    want = pairsets(name)
    if [len(x) for x in want] != [2, 2, 2] or len(set(name)) != 15: return None
    return PAIRCOUNT.get(want, 0)
jim = nkeys('JIMDOUGLASCRABTREE')
prof = [s for s in sample_names(20000, lambda f, m, l: f + l) if sig(s) == (2, 2, 2) + (1,) * 12]
random.shuffle(prof); prof = prof[:300]
ks = [nkeys(s) for s in prof]
res['H40'] = {'n_words': len(words), 'n_perms': len(perms), 'jim': jim, 'names_tested': len(ks), 'frac_ge1': sum(k >= 1 for k in ks) / len(ks),
              'mean_keys': sum(ks) / len(ks), 'examples': [s for s, k in zip(prof, ks) if k >= 1][:10],
              'profile_rate': len([1 for s in sample_names(20000, lambda f, m, l: f + l) if sig(s) == (2, 2, 2) + (1,) * 12]) / 20000}
print('H40', res['H40'])
# ---------------------------------------------------------------- H54a: running keys from the Zodiac's letters
def dec(ct, key, mode):
    o = []
    for c, k in zip(ct, key):
        a, b = ord(c) - 65, ord(k) - 65
        o.append(chr(65 + ((a - b) if mode == 'vig' else (b - a) if mode == 'beau' else (a + b)) % 26))
    return ''.join(o)
zl = [w for w in re.findall(r'[A-Z]+', re.sub(r"'", '', open(os.path.join(HERE, '..', '..', 'zodiac-z32-cipher', 'data', 'zodiac-letters-combined.txt')).read().upper()))]
zkeys = set()
for i in range(len(zl)):
    s = ''.join(zl[i:i+10])
    if len(s) >= 18 and LASTP not in s: zkeys.add(s[:18])
zkeys = sorted(zkeys)
gut = re.sub('[^A-Z ]', '', open(sorted(__import__('glob').glob('/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/a9f2f8c8-5b8c-4f16-86b9-93b568bdf349/scratchpad/corp/gut/*.txt'))[3], errors='replace').read().upper()[20000:400000]).split()
gkeys = set()
while len(gkeys) < len(zkeys):
    i = random.randrange(len(gut) - 10); s = ''.join(gut[i:i+10])
    if len(s) >= 18: gkeys.add(s[:18])
gkeys = sorted(gkeys)
rk = {}
for mode in ('vig', 'beau', 'var'):
    zs = lm.score([dec(LASTP, k, mode) for k in zkeys]); gs = lm.score([dec(LASTP, k, mode) for k in gkeys])
    zb = max(range(len(zkeys)), key=lambda i: zs[i][0])
    rk[mode] = {'zodiac_best': zs[zb][0], 'zodiac_best_key': zkeys[zb], 'zodiac_best_pt': zs[zb][3],
                'null_best': max(x[0] for x in gs), 'null_median_best': None, 'n': len(zkeys)}
res['H54a'] = rk
print('H54a', rk)
# ---------------------------------------------------------------- S09: Z340 opens with 18 distinct symbols
first_rep = next(i for i in range(len(Z340)) if Z340[i] in Z340[:i])
sh = 0; NSH = 20000; z = list(Z340)
for _ in range(NSH):
    random.shuffle(z)
    if len(set(z[:first_rep])) == first_rep: sh += 1
res['S09'] = {'first_repeat_pos': first_rep + 1, 'p_shuffle': sh / NSH}
print('S09', res['S09'])
# ---------------------------------------------------------------- H56: homophone counts of the distinct letters sum to 27
dl = sorted(set(LASTP)); s27 = sum(len(HOMS[c]) for c in dl)
keyletters = sorted(HOMS); hits = 0; NT = 50000
for _ in range(NT):
    if sum(len(HOMS[c]) for c in random.sample(keyletters, len(dl))) == s27: hits += 1
res['H56'] = {'sum': s27, 'p_random_9_letters': hits / NT}
print('H56', res['H56'])
json.dump(res, open(os.path.join(HERE, 'results', 'leadtests.json'), 'w'))
