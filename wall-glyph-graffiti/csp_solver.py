"""Exhaustive word-pattern CSP for a monoalphabetic cipher with word breaks.
Every 'core' word must be a dictionary word, except up to MAXMISS of them.
usage: python csp_solver.py <wordlist> [topN] [maxmiss] [merge:EU,IJ,KL]"""
import sys, math, collections, unicodedata
wl = sys.argv[1]; TOP = int(sys.argv[2]) if len(sys.argv) > 2 else 30000
MAXMISS = int(sys.argv[3]) if len(sys.argv) > 3 else 1
merges = sys.argv[4].split(',') if len(sys.argv) > 4 and sys.argv[4] else []

def norm(w):
    w = unicodedata.normalize('NFD', w.lower())
    w = ''.join(c for c in w if unicodedata.category(c) != 'Mn').replace('ς', 'σ')
    return w if w.isalpha() else None

freq = collections.OrderedDict()
for line in open(wl, encoding='utf8'):
    p = line.split()
    if len(p) != 2: continue
    w = norm(p[0])
    if w and w not in freq: freq[w] = int(p[1])
    if len(freq) >= TOP: break
tot = sum(freq.values())

import os
CORE = os.environ['CORE'].split() if os.environ.get('CORE') else ['DFK', 'EGHIAC', 'AHIU', 'CDBA', 'OP', 'QPA', 'BRSK', 'EGHJAC', 'AHG', 'IAE', 'FKXEKA', 'IAU', 'AP']
def canon(w):
    for m in merges: w = w.replace(m[1], m[0])
    return w
CORE = [canon(w) for w in CORE]
uniq = list(dict.fromkeys(CORE)); mult = collections.Counter(CORE)

def pat(w):
    m = {}; return tuple(m.setdefault(c, len(m)) for c in w)
bypat = collections.defaultdict(list)
for w, f in freq.items(): bypat[pat(w)].append((math.log(f / tot), w))
cands = {w: bypat[pat(w)] for w in uniq}

best = []

import time
T0 = time.time(); TLIM = float(__import__('os').environ.get('TLIM', '80'))
def consistent(w, fwd, rev):
    out = []
    for lp, cw in cands[w]:
        ok = True; loc = {}
        for g, c in zip(w, cw):
            m = fwd.get(g) or loc.get(g)
            if m is not None:
                if m != c: ok = False; break
            else:
                r = rev.get(c)
                if r is not None and r != g: ok = False; break
                if c in loc.values() and loc.get(g) != c: ok = False; break
                loc[g] = c
        if ok: out.append((lp, cw))
    return out

def dfs(remaining, fwd, rev, score, miss):
    if time.time() - T0 > TLIM: return
    if not remaining:
        best.append((score, dict(fwd))); return
    opts = []
    for w in remaining:
        cs = consistent(w, fwd, rev)
        if not cs and miss >= MAXMISS: return
        opts.append((len(cs), w, cs))
    opts.sort()
    n, w, cs = opts[0]
    rest = [x for x in remaining if x != w]
    for lp, cw in cs[:400]:
        added = []
        for g, c in zip(w, cw):
            if g not in fwd: fwd[g] = c; rev[c] = g; added.append(g)
        dfs(rest, fwd, rev, score + lp * mult[w], miss)
        for g in added: del rev[fwd[g]]; del fwd[g]
    if miss < MAXMISS:
        dfs(rest, fwd, rev, score + math.log(0.3 / tot) * mult[w], miss + 1)

dfs(uniq, {}, {}, 0.0, 0)
best.sort(key=lambda x: -x[0])
seen = set(); k = 0
print(f'{len(best)} full solutions')
for sc, m in best:
    dec = ' '.join(''.join(m.get(g, '?') for g in w) for w in (CORE if os.environ.get('CORE') else [canon(x) for x in ['DFK','EGHIAC','AHIU','CDBA','OP','QPA','BRSK','EGHJAC','AHG','CDBA','IAE','FKXEKA','IAU','ETAAP','AP','EG','MNEALJILU']]))
    if dec in seen: continue
    seen.add(dec); print(round(sc, 1), dec); k += 1
    if k >= 12: break
