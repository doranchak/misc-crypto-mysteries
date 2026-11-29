import random, sys
from lmsolve import load_corpus, LM
from lmsolve2 import run
text, alpha = load_corpus(sys.argv[1])
lm = LM(text[:3_000_000], alpha)
rr = random.Random(int(sys.argv[2]) if len(sys.argv) > 2 else 1)
st = rr.randrange(len(text) - 5000)
seg = text[st:st + 3000].split(' ')[1:]
words = []; n = 0
for w in seg:
    if n > 346: break
    words.append(list(w)); n += len(w)
syms = [chr(0x100 + i) for i in range(len(alpha))]
key = dict(zip(alpha, rr.sample(syms, len(alpha))))
cw = [[key[c] for c in w] for w in words]
res = [run(lm, cw, int(sys.argv[3]) if len(sys.argv) > 3 else 25000, random.Random(r)) for r in range(3)]
b, k = max(res)
pt = ' '.join(''.join(lm.alpha[k[g] - 1] for g in w) for w in cw)
print('orig:', ' '.join(''.join(w) for w in words)[:200])
print('solv:', pt[:200]); print('score/glyph', b / n)
