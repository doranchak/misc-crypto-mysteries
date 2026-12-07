"""All pre-solution statistics for the report -> stats.json.
  python3 stats.py <dir with kafka.txt and de50k.txt>"""
import sys, os, json, random, collections, math, statistics as st, unicodedata, re
import ct, blocks, calib, lm
D = sys.argv[1].rstrip('/') + '/'
calib.D = D
out = {}
s = ct.stream(); N = len(s); c = collections.Counter(s)
out['letters'] = N; out['words'] = len(ct.word_letters())
out['ic'] = sum(v * (v - 1) for v in c.values()) / (N * (N - 1))
out['freq'] = {k: v for k, v in c.most_common()}
# German reference monograms (Colossus table, 650M letters)
lp, _ = lm.load('german', 1)
out['german_pct'] = {k: 100 * 10 ** v for k, v in lp.items()}
# symbol inventory with apostrophes
sy = [t for lab, w in ct.words() for t in ct.symbols_of(w)]
out['symbols'] = dict(collections.Counter(sy).most_common())
raw = collections.Counter(ch for lab, w in ct.words() for ch in w if ch.isalpha())
out['diacritics'] = {k: v for k, v in raw.items() if k not in 'abcdefghijklmnopqrstuvwxyz'}
# adjacency structure (MI z-score vs within-word shuffle), calibrated on German controls
gw = calib.german_words(); rnd = random.Random(5)
def sample(n=N):
    i = rnd.randrange(len(gw) - 400); o = []; L = 0
    while L < n: o.append(gw[i]); L += len(gw[i]); i += 1
    return o
res = collections.defaultdict(list)
for k in range(20):
    ws = sample()
    res['German plaintext'].append(calib.z(ws, rnd))
    sub = dict(zip('abcdefghijklmnopqrstuvwxyz', rnd.sample('abcdefghijklmnopqrstuvwxyz', 26)))
    res['German, any letter substitution'].append(calib.z([''.join(sub[x] for x in w) for w in ws], rnd))
    res['German, every word reversed'].append(calib.z([w[::-1] for w in ws], rnd))
    s2 = ''.join(ws); tr = s2[::2] + s2[1::2]; o = []; kk = 0
    for w in ws: o.append(tr[kk:kk + len(w)]); kk += len(w)
    res['German, rail fence 2, fake spaces'].append(calib.z(o, rnd))
    cols = 7; key = rnd.sample(range(cols), cols); tr = ''.join(s2[x::cols] for x in key); o = []; kk = 0
    for w in ws: o.append(tr[kk:kk + len(w)]); kk += len(w)
    res['German, keyed columnar 7, fake spaces'].append(calib.z(o, rnd))
out['mi_z_controls'] = {k: [st.mean(v), st.stdev(v)] for k, v in res.items()}
out['mi_z_cipher'] = calib.z(ct.word_letters(), rnd, 300)
# word-anagram test
def fold(w):
    w = w.lower().replace('ß', 'ss'); w = unicodedata.normalize('NFD', w); return ''.join(x for x in w if 'a' <= x <= 'z')
keys = set()
for i, ln in enumerate(open(D + 'de50k.txt', encoding='utf-8')):
    if i >= 50000: break
    w = fold(ln.split()[0])
    if w: keys.add(''.join(sorted(w)))
ws = ct.word_letters()
hit = lambda W: sum(''.join(sorted(w)) in keys for w in W) / len(W)
real = hit(ws); pool = list(''.join(ws)); nul = []
for t in range(200):
    rnd.shuffle(pool); k = 0; W = []
    for w in ws: W.append(''.join(pool[k:k + len(w)])); k += len(w)
    nul.append(hit(W))
out['anagram'] = {'real': real, 'null_mean': st.mean(nul), 'null_sd': st.stdev(nul)}
# blocks: lengths and pairwise letter-count chi2 (Ernst's "same passage 7 times")
S = blocks.section_letters()
out['section_lengths'] = list(map(len, S))
A = 'abcdefghijklmnopqrstuvwxyz'
def chi(a, b):
    ca, cb = collections.Counter(a), collections.Counter(b); na, nb = len(a), len(b); t = 0
    for x in A:
        if ca[x] + cb[x]: t += (ca[x] / na - cb[x] / nb) ** 2 / ((ca[x] + cb[x]) / (na + nb))
    return t * na * nb / (na + nb)
S6 = S[:6]
out['block_chi2'] = st.mean([chi(S6[i], S6[j]) for i in range(6) for j in range(i + 1, 6)])
g = ''.join(gw); nl = []
for t in range(200):
    seg = []
    for L in map(len, S6):
        i = rnd.randrange(len(g) - L); seg.append(g[i:i + L])
    nl.append(st.mean([chi(seg[i], seg[j]) for i in range(6) for j in range(i + 1, 6)]))
out['block_chi2_null'] = [st.mean(nl), st.stdev(nl)]
# marks
V = set('aeiouöüê')
ws_raw = [w for l, w in ct.words()]
dot = [w for w in ws_raw if re.fullmatch(r"([^\s.]'?\.)+'?", w)]
out['dotted_groups'] = dot
out['dotted_vowels'] = sum(ch in V for w in dot for ch in w)
out['dotted_letters'] = sum(ch.isalpha() for w in dot for ch in w)
json.dump(out, open('stats.json', 'w'), indent=1, ensure_ascii=False)
print(json.dumps({k: out[k] for k in ('letters', 'words', 'ic', 'mi_z_cipher', 'anagram', 'section_lengths', 'block_chi2', 'block_chi2_null', 'dotted_letters', 'dotted_vowels')}, indent=0))
print(out['mi_z_controls'])
