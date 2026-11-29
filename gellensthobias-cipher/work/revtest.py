import sys, random, re
from lmsolve import load_corpus, LM, parse
from lmsolve2 import run
tx, corp = sys.argv[1], sys.argv[2]
text, alpha = load_corpus(corp); lm = LM(text[:2_000_000], alpha)
words = [[g[0] for g in w] for w in parse(tx)]
n = sum(len(w) for w in words)
variants = {'fwd': words, 'rev_each_word': [w[::-1] for w in words], 'rev_all': [w[::-1] for w in words[::-1]]}
for k, ws in variants.items():
    b = max(run(lm, ws, 25000, random.Random(r)) for r in range(2))
    print(k, round(b[0] / n, 3), ' '.join(''.join(lm.alpha[b[1][g]-1] for g in w) for w in ws)[:150], flush=True)
