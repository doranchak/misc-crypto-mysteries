"""Build phoneme n-gram byte tables (AZdecrypt-style log-count bytes) from an English text via CMUdict.
Alphabet: 39 ARPAbet phonemes as single chars + '_' word space.
Usage: python3.11 -I phon_lm.py CMUDICT TEXT OUTDIR
Writes OUTDIR/ph{4,5}{,s}.bin (s = with word spaces), OUTDIR/alph.txt, OUTDIR/phon_train.txt, phon_test.txt"""
import sys, re, os, math
import numpy as np
PH = {'AA':'1','AE':'2','AH':'3','AO':'4','AW':'5','AY':'6','EH':'7','ER':'8','EY':'9','IH':'0','IY':'!','OW':'$','OY':'%','UH':'&','UW':'*',
      'B':'b','CH':'c','D':'d','DH':'D','F':'f','G':'g','HH':'h','JH':'j','K':'k','L':'l','M':'m','N':'n','NG':'N','P':'p','R':'r',
      'S':'s','SH':'S','T':'t','TH':'T','V':'v','W':'w','Y':'y','Z':'z','ZH':'Z'}
ALPH = ''.join(sorted(PH.values())) + '_'
cmu = {}
for line in open(sys.argv[1], encoding='latin-1'):
    p = line.split('#')[0].split()
    if not p: continue
    w = p[0]
    if '(' in w: continue
    cmu[w] = ''.join(PH[re.sub(r'\d', '', x)] for x in p[1:])
text = open(sys.argv[2], encoding='utf-8', errors='replace').read().lower()
words = re.findall(r"[a-z']+", text)
out = sys.argv[3]; os.makedirs(out, exist_ok=True)
seqs = []; cur = []
for w in words:
    if w in cmu: cur.append(cmu[w])
    else:
        if len(cur) > 3: seqs.append(cur)
        cur = []
if cur: seqs.append(cur)
ntrain = int(len(seqs) * 0.9)
train, test = seqs[:ntrain], seqs[ntrain:]
open(f'{out}/alph.txt', 'w').write(ALPH)
open(f'{out}/phon_train.txt', 'w').write('\n'.join('_'.join(s) for s in train))
open(f'{out}/phon_test.txt', 'w').write('\n'.join('_'.join(s) for s in test))
A = len(ALPH); ix = {c: i for i, c in enumerate(ALPH)}
for n in (4, 5):
    for spaced in (False, True):
        cnt = np.zeros(A ** n, dtype=np.int64)
        for s in train:
            st = '_'.join(s) if spaced else ''.join(s)
            v = np.array([ix[c] for c in st], dtype=np.int64)
            if len(v) < n: continue
            idx = np.zeros(len(v) - n + 1, dtype=np.int64)
            for k in range(n): idx = idx * A + v[k:len(v) - n + 1 + k]
            np.add.at(cnt, idx, 1)
        nz = cnt > 0
        K = 193.0 / math.log(cnt.max())
        b = np.zeros(A ** n, dtype=np.uint8)
        b[nz] = np.clip(np.round(7 + K * np.log(cnt[nz])), 1, 255).astype(np.uint8)
        b.tofile(f'{out}/ph{n}{"s" if spaced else ""}.bin')
        print(n, spaced, 'nonzero', nz.mean(), 'max', cnt.max())
print('alphabet', ALPH, len(ALPH), 'train seqs', len(train), 'phonemes', sum(len(''.join(s)) for s in train))
