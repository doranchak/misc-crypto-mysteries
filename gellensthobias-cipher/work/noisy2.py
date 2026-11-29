import random, sys
from lmsolve import load_corpus
from fastlm import SLM, anneal, decode
text, alpha = load_corpus(sys.argv[1]); lm = SLM(text[:3_000_000], alpha)
sub, ins, dele = map(float, sys.argv[2:5]); R = int(sys.argv[5]); I = int(sys.argv[6])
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
        if rr.random() < dele: continue
        o.append(key[c] if rr.random() >= sub else rr.choice(syms))
        if rr.random() < ins: o.append(rr.choice(syms[:6]))
    if o: cw.append(o)
N = sum(len(w) for w in cw)
res = max((anneal(lm, cw, I, random.Random(r)) for r in range(R)), key=lambda x: x[0])
print(f'sub={sub} ins={ins} del={dele} score/g={res[0]/N:.3f}\n  orig {" ".join("".join(w) for w in words)[:120]}\n  solv {decode(cw, res[1])[:120]}')
