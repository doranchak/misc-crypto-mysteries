"""Dead-end tests recorded in the report (scores only, no candidate texts).
usage: python3.11 -I deadends.py <ciphertext.txt> <english_corpus.txt> <count_1w.txt> <out.json>"""
import sys, re, random, json, collections
ct = open(sys.argv[1]).read().lower(); en = open(sys.argv[2]).read().lower()
W = set()
for i, l in enumerate(open(sys.argv[3])):
    if i >= 30000: break
    W.add(l.split('\t')[0])
SHORT = set('a i am an as at be by do go he if in is it me my no of oh on or ok so to up us we ye'.split())
W = {w for w in W if len(w) > 2} | SHORT
cw = re.findall('[a-z]+', ct); s = ''.join(cw); N = len(s)
def ic(t):
    c = collections.Counter(t); n = len(t); return sum(v*(v-1) for v in c.values()) / (n*(n-1))
out = {'letters': N, 'words': len(cw), 'distinct': len(set(s)), 'IC': round(ic(s), 4)}
# English baseline windows
ew = re.findall('[a-z]+', en); rng = random.Random(3); ics, ds = [], []
FW = set('the of and to a in is it that was he for on are with as his they be at'.split())
while len(ics) < 5000:
    i = rng.randrange(len(ew) - 80); w = []
    while sum(map(len, w)) < 158: w.append(ew[i]); i += 1
    if sum(x in FW for x in w) < 0.2 * len(w): continue
    t = ''.join(w); ics.append(ic(t)); ds.append(len(set(t)))
mu = sum(ics)/len(ics); sd = (sum((x-mu)**2 for x in ics)/len(ics))**.5
out['english_158_windows'] = {'IC_mean': round(mu, 4), 'IC_sd': round(sd, 4), 'IC_max': round(max(ics), 4),
    'distinct_mean': round(sum(ds)/len(ds), 1), 'distinct_min': min(ds),
    'n_with_IC_ge_obs': sum(x >= out['IC'] for x in ics), 'n_with_distinct_le_14': sum(d <= 14 for d in ds)}
# Bijective maps: coverage of dictionary words after decoding (any bijection keeps IC 0.109, so these are formalities)
ROWS = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
def rowshift(k):
    m = {}
    for r in ROWS:
        for i, c in enumerate(r): m[c] = r[(i + k) % len(r)]
    return m
def cov(m):
    d = [''.join(m.get(c, c) for c in w) for w in cw]; return round(sum(x in W for x in d) / len(d), 3)
maps = {}
for k in range(1, 10): maps[f'QWERTY row shift {k:+d}'] = rowshift(k)
maps['QWERTY left-right mirror'] = {c: r[len(r)-1-i] for r in ROWS for i, c in enumerate(r)}
qw = 'qwertyuiopasdfghjkl;zxcvbnm,./'; dv = "',.pyfgcrlaoeuidhtns;qjkxbmwvz"; cm = 'qwfpgjluy;arstdhneiozxcvbkm,./'
maps['QWERTY->Dvorak'] = dict(zip(qw, dv)); maps['Dvorak->QWERTY'] = dict(zip(dv, qw))
maps['QWERTY->Colemak'] = dict(zip(qw, cm)); maps['Colemak->QWERTY'] = dict(zip(cm, qw))
A = 'abcdefghijklmnopqrstuvwxyz'
maps['Atbash'] = dict(zip(A, A[::-1]))
for k in range(1, 26): maps[f'Caesar {k}'] = {c: A[(A.index(c) + k) % 26] for c in A}
out['bijective_maps_dictionary_coverage'] = {k: cov(m) for k, m in maps.items()}
out['bijective_best'] = max(out['bijective_maps_dictionary_coverage'].items(), key=lambda x: x[1])
# Monome-dinome (straddling checkerboard with letters): the letters that never end a word act as row prefixes
def parse(w, R):
    o = []; i = 0
    while i < len(w):
        if w[i] in R:
            if i + 1 >= len(w): return None
            o.append(w[i:i+2]); i += 2
        else: o.append(w[i]); i += 1
    return o
md = {}
for R in ['tkwiyf', 'tiyf', 'iyw', 'iy']:
    P = [parse(w, R) for w in cw]
    if any(p is None for p in P): continue
    toks = [x for p in P for x in p]; c = collections.Counter(toks); n = len(toks)
    md[R] = {'tokens': n, 'distinct': len(c), 'IC': round(sum(v*(v-1) for v in c.values())/(n*(n-1)), 4),
             'top6_share': round(sum(v for _, v in c.most_common(6))/n, 3)}
out['monome_dinome_parses'] = md
out['english_top6_letter_share'] = 0.51
json.dump(out, open(sys.argv[4], 'w'), indent=1)
print(json.dumps({k: v for k, v in out.items() if k != 'bijective_maps_dictionary_coverage'}, indent=1))
