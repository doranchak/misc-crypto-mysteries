import random, sys
from lmsolve import load_corpus, LM
from lmsolve2 import run
text, alpha = load_corpus(sys.argv[1]); lm = LM(text[:3_000_000], alpha)
sub, ins, dele = map(float, sys.argv[2:5])
rr = random.Random(11); st = rr.randrange(len(text) - 5000)
words = []; n = 0
for w in text[st:st + 3000].split(' ')[1:]:
    if n > 346: break
    words.append(list(w)); n += len(w)
syms = [chr(0x100 + i) for i in range(len(alpha))]
key = dict(zip(alpha, rr.sample(syms, len(alpha))))
cw = []
for w in words:
    o = []
    for c in w:
        r = rr.random()
        if r < dele: continue
        o.append(key[c] if rr.random() >= sub else rr.choice(syms))
        if rr.random() < ins: o.append(rr.choice(syms[:6]))  # insertions concentrated in few classes (connectors)
    if o: cw.append(o)
flat = [g for w in cw for g in w]; sh = flat[:]; rr.shuffle(sh)
ctrl = []; i = 0
for w in cw: ctrl.append(sh[i:i + len(w)]); i += len(w)
N = len(flat)
b = max(run(lm, cw, 25000, random.Random(r)) for r in range(2))
c = max(run(lm, ctrl, 25000, random.Random(r)) for r in range(2))
seg = ' '.join(''.join(w) for w in words); ref = lm.score_ids([lm.idx[ch] for ch in seg]) / n
print(f'sub={sub} ins={ins} del={dele} solve={b[0]/N:.3f} ctrl={c[0]/N:.3f} real={ref:.3f} frac={(b[0]-c[0])/(ref*N-c[0]):.2f}')
print(' ', ' '.join(''.join(lm.alpha[b[1][g]-1] for g in w) for w in cw)[:160])
