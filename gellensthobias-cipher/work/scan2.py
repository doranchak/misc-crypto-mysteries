import sys, random, os
from lmsolve import load_corpus, parse
from fastlm import SLM, anneal, decode
tx, cdir = sys.argv[1], sys.argv[2]; langs = sys.argv[3].split(','); R = int(sys.argv[4]); I = int(sys.argv[5])
mode = sys.argv[6] if len(sys.argv) > 6 else 'base'
words = parse(tx)
if mode == 'base': words = [[g[0] for g in w] for w in words]
flat = [g for w in words for g in w]; N = len(flat)
sh = flat[:]; random.Random(3).shuffle(sh); ctrl = []; i = 0
for w in words: ctrl.append(sh[i:i + len(w)]); i += len(w)
for lang in langs:
    p = os.path.join(cdir, lang + '.txt')
    text, alpha = load_corpus(p); lm = SLM(text[:2_500_000], alpha)
    b = max((anneal(lm, words, I, random.Random(r)) for r in range(R)), key=lambda x: x[0])
    c = max((anneal(lm, ctrl, I, random.Random(r)) for r in range(R)), key=lambda x: x[0])
    print(f'{lang:7} solve={b[0]/N:.3f} ctrl={c[0]/N:.3f} diff={(b[0]-c[0])/N:.3f}\n   {decode(words, b[1])[:230]}', flush=True)
