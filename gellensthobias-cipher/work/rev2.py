import sys, random
from lmsolve import load_corpus, parse
from fastlm import SLM, anneal, decode
tx, corp = sys.argv[1], sys.argv[2]; R = int(sys.argv[3]); I = int(sys.argv[4])
text, alpha = load_corpus(corp); lm = SLM(text[:2_500_000], alpha)
base = [[g[0] for g in w] for w in parse(tx)]
N = sum(map(len, base))
for lab, ws in [('fwd', base), ('rev_words', [w[::-1] for w in base]), ('rev_all', [w[::-1] for w in base[::-1]]), ('nospace', [[g for w in base for g in w]])]:
    b = max((anneal(lm, ws, I, random.Random(r)) for r in range(R)), key=lambda x: x[0])
    print(f'{lab:10} {b[0]/N:.3f} | {decode(ws, b[1])[:160]}', flush=True)
