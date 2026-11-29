import sys, random, itertools
from lmsolve import load_corpus, parse
from fastlm import SLM, anneal, decode
tx, corp = sys.argv[1], sys.argv[2]; R = int(sys.argv[3]); I = int(sys.argv[4])
text, alpha = load_corpus(corp); lm = SLM(text[:2_500_000], alpha)
base = [[g[0] for g in w] for w in parse(tx)]
def evaluate(words, label):
    words = [w for w in words if w]
    flat = [g for w in words for g in w]; N = len(flat)
    sh = flat[:]; random.Random(3).shuffle(sh); ctrl = []; i = 0
    for w in words: ctrl.append(sh[i:i + len(w)]); i += len(w)
    b = max((anneal(lm, words, I, random.Random(r)) for r in range(R)), key=lambda x: x[0])
    c = max((anneal(lm, ctrl, I, random.Random(r)) for r in range(R)), key=lambda x: x[0])
    print(f'{label:18} N={N} solve={b[0]/N:.3f} ctrl={c[0]/N:.3f} diff={(b[0]-c[0])/N:.3f} | {decode(words, b[1])[:150]}', flush=True)
evaluate(base, 'base')
for g in 'nurcxaido':
    evaluate([[x for x in w if x != g] for w in base], f'del {g}')
for a, b in [('a','d'),('a','o'),('d','o'),('r','c'),('r','n'),('u','n'),('x','c'),('l','k'),('K','r'),('e','a')]:
    evaluate([[a if x == b else x for x in w] for w in base], f'merge {a}{b}')
