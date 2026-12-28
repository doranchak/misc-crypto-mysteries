"""Frequency / IC / keyboard-geometry battery.

Run (from the report folder):
  /opt/homebrew/bin/python3.11 -I work/stats.py CORPUS_DIR
CORPUS_DIR holds plain-text Project Gutenberg books (pg1342, pg1661, pg2701, pg84 were used).
Writes results/stats.txt and results/stats.json. Prints numbers only.
"""
import glob
import json
import os
import random
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (ROWS_TXT, LETTERS, SEGMENTS, N, KB, POS, LEFT, HOME, FINGER, ABC, ROOT,
                    dist, ic, english_letters)

random.seed(20190308)
corpus = sorted(glob.glob(os.path.join(sys.argv[1], '*.txt')))
EN_WORDS = english_letters(corpus)
EN = ''.join(EN_WORDS)

out, J = [], {}


def P(*a):
    out.append(' '.join(str(x) for x in a))


# ------------------------------------------------------------------ basics
cnt = Counter(LETTERS)
P(f'rows {len(ROWS_TXT)}, letters {N}, black cells {sum(r.count("#") for r in ROWS_TXT)}, '
  f'distinct letters {len(cnt)}')
P('row lengths (cells, incl. black):', [len(r) for r in ROWS_TXT])
P('frequency:', ' '.join(f'{k}{v}' for k, v in cnt.most_common()))
P('absent:', ''.join(c for c in ABC if c not in cnt))
J['freq'] = dict(cnt.most_common())
J['ic'] = ic(LETTERS)
P(f'IC {J["ic"]:.4f}')

# English 316-letter windows: IC and distinct-letter count
ics, dis = [], []
for _ in range(20000):
    i = random.randrange(len(EN) - N)
    w = EN[i:i + N]
    ics.append(ic(w))
    dis.append(len(set(w)))
ics.sort()
m = sum(ics) / len(ics)
sd = (sum((x - m) ** 2 for x in ics) / len(ics)) ** .5
P(f'English {N}-letter windows (20,000 from {len(corpus)} Gutenberg novels): IC mean {m:.4f} sd {sd:.4f} '
  f'max {ics[-1]:.4f}; observed is {(J["ic"] - m) / sd:.1f} sd above the mean')
P(f'  distinct letters in English windows: mean {sum(dis)/len(dis):.1f}, min {min(dis)}; observed {len(cnt)}')
J['en_ic'] = dict(mean=m, sd=sd, max=ics[-1], z=(J['ic'] - m) / sd)
J['en_distinct'] = dict(mean=sum(dis) / len(dis), min=min(dis))

# top-10 share
top10 = sum(v for _, v in cnt.most_common(10))
en_top10 = []
for _ in range(5000):
    i = random.randrange(len(EN) - N)
    en_top10.append(sum(v for _, v in Counter(EN[i:i + N]).most_common(10)))
P(f'share of the 10 most common letters: observed {top10}/{N} = {top10/N:.3f}; English windows mean '
  f'{sum(en_top10)/len(en_top10)/N:.3f}, max {max(en_top10)/N:.3f}')
J['top10_share'] = top10 / N
J['en_top10_max'] = max(en_top10) / N
J['en_top10_mean'] = sum(en_top10) / len(en_top10) / N
P()

# ------------------------------------------------------------------ segments
P('segments between black cells (row ends also split):', [len(s) for s in SEGMENTS])
stream = '|'.join(ROWS_TXT)
cont = [s for s in stream.replace('|', '').split('#') if s]
P('segments if rows run on:', [len(s) for s in cont])
P(f'  mean length {sum(map(len, SEGMENTS))/len(SEGMENTS):.1f} (row-split) / '
  f'{sum(map(len, cont))/len(cont):.1f} (run-on); English words mean '
  f'{sum(map(len, EN_WORDS))/len(EN_WORDS):.1f}')
odd = sum(len(s) % 2 for s in SEGMENTS)
P(f'  odd-length segments: {odd}/{len(SEGMENTS)} (a 2-letters-per-letter code needs 0)')
J['segments'] = [len(s) for s in SEGMENTS]
J['segments_runon'] = [len(s) for s in cont]
P()

# ------------------------------------------------------------------ digraph (2 letters per plain letter) check
for off in (0, 1):
    for nm, src in (('whole stream', [LETTERS]), ('per segment', SEGMENTS)):
        pairs = [x[i:i + 2] for x in src for i in range(off, len(x) - 1, 2)]
        cp = Counter(pairs)
        P(f'digraphs, {nm}, offset {off}: {len(pairs)} pairs, {len(cp)} distinct, IC {ic(pairs):.4f} '
          f'(a 2-letters-per-letter code over English: <= ~26 distinct, IC ~0.066)')
        J[f'digraph_{nm.split()[0]}_{off}'] = dict(pairs=len(pairs), distinct=len(cp), ic=ic(pairs))

# ------------------------------------------------------------------ per-line keys? (u/NickSB2013's question)
rowl = [r.replace('#', '') for r in ROWS_TXT]
row_ic = sum(ic(r) for r in rowl) / len(rowl)
def chi2(rows_):
    tot = Counter(''.join(rows_))
    n = sum(tot.values())
    x = 0.0
    for r in rows_:
        cr = Counter(r)
        for c, v in tot.items():
            e = len(r) * v / n
            x += (cr[c] - e) ** 2 / e
    return x
obs_chi = chi2(rowl)
L_ = list(LETTERS)
ge = 0
for _ in range(5000):
    random.shuffle(L_)
    i, rr = 0, []
    for r in rowl:
        rr.append(''.join(L_[i:i + len(r)]))
        i += len(r)
    ge += chi2(rr) >= obs_chi
en_row = []
for _ in range(5000):
    i = random.randrange(len(EN) - 20)
    en_row.append(ic(EN[i:i + 15]))
P(f'per-row IC (unbiased) mean {row_ic:.4f}; English 15-letter windows mean {sum(en_row)/len(en_row):.4f}')
P(f'row-by-letter chi-square {obs_chi:.1f}; same letters reshuffled across rows give >= this in {ge}/5000 '
  f'(rows share one letter distribution; per-line keys over English would make rows differ)')
J['rows_homog'] = dict(row_ic=row_ic, chi2=obs_chi, p=(ge + 1) / 5001)
top_by_row = [''.join(c for c, _ in Counter(r).most_common(3)) for r in rowl]
P('3 most common letters per row:', ' '.join(top_by_row))

# ------------------------------------------------------------------ n-grams
for n in (2, 3, 4):
    c = Counter(s[i:i + n] for s in SEGMENTS for i in range(len(s) - n + 1))
    P(f'top {n}-grams:', ' '.join(f'{k}{v}' for k, v in c.most_common(14)))
    J[f'top{n}'] = c.most_common(25)
P()

# ------------------------------------------------------------------ keyboard geometry
def bigrams(segs):
    return [(s[i], s[i + 1]) for s in segs for i in range(len(s) - 1)]


def roll3(segs):
    """three keys in a row on one keyboard row, stepping one key each time the same way (LKJ, ASD, DFG...)"""
    k = 0
    for s in segs:
        for i in range(len(s) - 2):
            a, b, c = s[i:i + 3]
            (ra, ia), (rb, ib), (rc, ic_) = POS[a], POS[b], POS[c]
            if ra == rb == rc and ib - ia == ic_ - ib and abs(ib - ia) == 1:
                k += 1
    return k


def geo(segs):
    bg = bigrams(segs)
    d = [(a, b) for a, b in bg if a != b]
    letters = ''.join(segs)
    return dict(
        home=sum(c in HOME for c in letters) / len(letters),
        alt=sum((a in LEFT) != (b in LEFT) for a, b in d) / len(d),
        samefinger=sum(FINGER[a] == FINGER[b] for a, b in d) / len(d),
        adjacent=sum(dist(a, b) < 1.3 for a, b in d) / len(d),
        meandist=sum(dist(a, b) for a, b in d) / len(d),
        roll3=roll3(segs),
        doubles=sum(a == b for a, b in bg) / len(bg),
    )


obs = geo(SEGMENTS)
J['geo_obs'] = obs
lens = [len(s) for s in SEGMENTS]


def cut(stream_, lens_):
    res, i = [], 0
    for L in lens_:
        res.append(stream_[i:i + L])
        i += L
    return res


TR = 20000
nulls = {}
# N1 relabel: same text, random one-to-one key (substitution of anything, key unrelated to keyboard)
rel = []
for _ in range(TR):
    p = list(ABC)
    random.shuffle(p)
    m_ = dict(zip(ABC, p))
    rel.append(geo([''.join(m_[c] for c in s) for s in SEGMENTS]))
nulls['relabel'] = rel
# N2 shuffle: same letters, random order
sh = []
L_ = list(LETTERS)
for _ in range(TR):
    random.shuffle(L_)
    sh.append(geo(cut(''.join(L_), lens)))
nulls['shuffle'] = sh
# N3 English words (plain text typed on QWERTY), word-internal bigrams, ~316 letters per sample
en = []
for _ in range(5000):
    i = random.randrange(len(EN_WORDS) - 200)
    segs, tot = [], 0
    while tot < N:
        w = EN_WORDS[i]
        segs.append(w)
        tot += len(w)
        i += 1
    en.append(geo(segs))
nulls['english'] = en

P('keyboard statistic        observed | relabel (any 1:1 key)      | shuffled order             | English plain text')
J['geo_null'] = {}
for k in obs:
    row = f'{k:12s} {obs[k]:10.3f} |'
    J['geo_null'][k] = {}
    for nm in ('relabel', 'shuffle', 'english'):
        v = sorted(x[k] for x in nulls[nm])
        mu = sum(v) / len(v)
        sdv = (sum((x - mu) ** 2 for x in v) / len(v)) ** .5
        hi = sum(x >= obs[k] for x in v) / len(v)
        lo = sum(x <= obs[k] for x in v) / len(v)
        pv = min(hi, lo)
        J['geo_null'][k][nm] = dict(mean=mu, sd=sdv, min=v[0], max=v[-1], p_hi=hi, p_lo=lo)
        row += f' {mu:7.3f}±{sdv:5.3f} p={pv:<8.5f}|'
    P(row)
P(f'(p = share of {TR:,} null samples at least as extreme in the observed direction; 0 means none)')
P()

# ------------------------------------------------------------------ joint / prespecified tests
k_joint = sum(1 for x in nulls['relabel'] if x['home'] >= obs['home'] and x['alt'] >= obs['alt']
              and x['roll3'] >= obs['roll3'])
P(f'relabel null, joint: home share >= {obs["home"]:.3f} AND alternation >= {obs["alt"]:.3f} AND rolls >= '
  f'{obs["roll3"]}: {k_joint}/{TR}')
J['joint_relabel'] = [k_joint, TR]
from math import comb
top11 = [c for c, _ in cnt.most_common(11)]
homek = set('ASDFJKL')
P(f'the 7 letter home keys ASDF JKL are all among the 11 most used letters ({"".join(top11)}): '
  f'{homek <= set(top11)}; chance under a random 1:1 key = C(19,4)/C(26,11) = '
  f'{comb(19, 4) / comb(26, 11):.2e}')
J['homekeys_top11_p'] = comb(19, 4) / comb(26, 11)
absent = [c for c in ABC if c not in cnt]
lnh = set('QWERTZXCVB')
P(f'absent letters {"".join(absent)} all lie on the left hand off the home row (QWERT ZXCVB): '
  f'{set(absent) <= lnh}; chance = C(10,6)/C(26,6) = {comb(10, 6) / comb(26, 6):.2e} (post hoc)')
J['absent_lefthand_p'] = comb(10, 6) / comb(26, 6)
import numpy as np
hits, total, where = 0, 0, []
for p in corpus:
    a = np.frombuffer(''.join(english_letters([p])).encode(), dtype=np.uint8) - 65
    oh = np.zeros((len(a) + 1, 26), dtype=np.int32)
    oh[np.arange(len(a)) + 1, a] = 1
    cs = oh.cumsum(0)
    c = cs[N:] - cs[:-N]
    v = (c * (c - 1)).sum(1) / (N * (N - 1))
    idx = np.where(v >= J['ic'])[0]
    total += len(v)
    hits += len(idx)
    if len(idx):
        where.append([os.path.basename(p), int(len(idx)), int(idx.min()), int(idx.max())])
P(f'every {N}-letter window of the {len(corpus)} books ({total:,}): {hits} reach IC >= observed, at {where} '
  f'(letter offsets: the title page + contents list of Frankenstein, "LETTER LETTER ... CHAPTER CHAPTER")')
J['en_ic_ge_obs'] = dict(hits=hits, total=total, where=where)

# which letters carry the geometry: hand / finger usage
hand = Counter('L' if c in LEFT else 'R' for c in LETTERS)
fing = Counter(FINGER[c] for c in LETTERS)
rowu = Counter(POS[c][0] for c in LETTERS)
P('hand usage:', dict(hand), ' finger usage:', dict(sorted(fing.items())),
  ' keyboard rows (top/home/bottom):', [rowu[0], rowu[1], rowu[2]])
J['hand'], J['finger'], J['rows'] = dict(hand), dict(fing), [rowu[0], rowu[1], rowu[2]]
mz = set('ASDFJKLEIN')
P(f'letters on the 8 home keys ASDF JKL (+;) plus the middle-finger/index reaches E, I, N: '
  f'{sum(c in mz for c in LETTERS)}/{N} = {sum(c in mz for c in LETTERS)/N:.3f}')
J['mashzone_share'] = sum(c in mz for c in LETTERS) / N

ce = Counter(EN)
J['en_freq'] = {c: ce[c] / len(EN) for c in ABC}
J['en_finger'] = {f: sum(ce[c] for c in ABC if FINGER[c] == f) / len(EN) for f in sorted(set(FINGER.values()))}
J['en_rows'] = [sum(ce[c] for c in KB[r]) / len(EN) for r in range(3)]
J['en_hand_left'] = sum(ce[c] for c in LEFT) / len(EN)
J['corpus'] = [os.path.basename(p) for p in corpus]

open(os.path.join(ROOT, 'results', 'stats.txt'), 'w').write('\n'.join(out) + '\n')
json.dump(J, open(os.path.join(ROOT, 'results', 'stats.json'), 'w'), indent=1)
print('\n'.join(out))
