"""Decode the rune text with a key (sym=PH ...) and segment each phrase into likely English words
(Viterbi over CMUdict pronunciations weighted by lyric word frequency). Unknown phonemes cost UNK each.
usage: segwords.py CMUDICT WORDFREQ VARIANT 'a=DH b=IH ...' [UNK]"""
import sys, re, math, collections, pickle, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
cmudict, wf, var, keystr = sys.argv[1:5]
UNK = float(sys.argv[5]) if len(sys.argv) > 5 else 9.0
def conv(ph):
    out = []
    for x in ph:
        base = re.sub(r'\d', '', x)
        if var in ('split', 'splitER', 'splitIU', 'splitIHUH'):
            gi, gu = {'splitIU': ('IY', 'UW'), 'splitIHUH': ('IH', 'UH')}.get(var, ("I'", "U'"))
            sp = {'AY': ['AA', gi], 'EY': ['EH', gi], 'OY': ['AO', gi], 'AW': ['AA', gu], 'OW': ['AO', gu]}
            if base in sp: out += sp[base]; continue
            if var == 'splitER' and base == 'ER': out += ['AH', 'R']; continue
        out.append(base)
    return tuple(out)
freq = {}
for line in open(wf):
    w, n = line.split(); freq[w] = int(n)
tot = sum(freq.values())
pron = {}
for line in open(cmudict, encoding='latin-1'):
    p = line.split('#')[0].split()
    if not p: continue
    w = p[0].split('(')[0]
    if w not in freq: continue
    ph = conv(p[1:]); lp = -math.log(freq[w] / tot)
    if ph not in pron or lp < pron[ph][1]: pron[ph] = (w, lp)
maxlen = max(len(k) for k in pron)
key = dict(kv.split('=') for kv in keystr.split())
from transcript import TOKENS, PUNCT
seq = [t for l in TOKENS for t in l]
phr = []; cur = []
for t in seq:
    if t in PUNCT:
        if cur: phr.append(cur); cur = []
    else: cur.append(t)
if cur: phr.append(cur)
total = 0
for p in phr:
    ph = [key.get(s, '?') for s in p]; n = len(ph)
    best = [0.0] + [1e18] * n; back = [None] * (n + 1)
    for i in range(1, n + 1):
        for L in range(1, min(maxlen, i) + 1):
            seg = tuple(ph[i - L:i])
            if seg in pron:
                c = best[i - L] + pron[seg][1]
                if c < best[i]: best[i] = c; back[i] = (i - L, pron[seg][0])
        c = best[i - 1] + UNK
        if c < best[i]: best[i] = c; back[i] = (i - 1, '<' + ph[i - 1] + '>')
    out = []; i = n
    while i > 0: j, w = back[i]; out.append(w); i = j
    total += best[n]
    print(' '.join(reversed(out)))
print('cost', round(total, 1))
