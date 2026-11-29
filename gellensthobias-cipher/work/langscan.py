"""Cross-language fit test: SA-solve the transcription and a glyph-shuffled control under each language LM.
usage: langscan.py transcription.txt corpdir lang1,lang2,... [restarts] [iters] [base|full]"""
import sys, os, random, math
from lmsolve import load_corpus, LM, parse
from lmsolve2 import run
tx, cdir, langs = sys.argv[1], sys.argv[2], sys.argv[3].split(',')
R = int(sys.argv[4]) if len(sys.argv) > 4 else 3
I = int(sys.argv[5]) if len(sys.argv) > 5 else 25000
mode = sys.argv[6] if len(sys.argv) > 6 else 'base'
words = parse(tx)
if mode == 'base': words = [[g[0] for g in w] for w in words]
flat = [g for w in words for g in w]
rnd0 = random.Random(99); sh = flat[:]; rnd0.shuffle(sh)
ctrl = []; i = 0
for w in words: ctrl.append(sh[i:i + len(w)]); i += len(w)
n = len(flat)
for lang in langs:
    path = os.path.join(cdir, lang + '.txt')
    if not os.path.exists(path) or os.path.getsize(path) < 50000:
        print(lang, 'missing/small'); continue
    text, alpha = load_corpus(path)
    if len(alpha) < 20: print(lang, 'alpha?', alpha); continue
    lm = LM(text[:2_000_000], alpha)
    # real-text reference: score random corpus passages with same glyph count
    rr = random.Random(5); refs = []
    for _ in range(20):
        st = rr.randrange(0, len(text) - 3000); seg = text[st:st + 3000].split(' ')[1:]
        s = ' '.join(seg); s = s[:int(n * 1.2)]
        ids = [lm.idx[c] for c in s]
        refs.append(lm.score_ids(ids) / max(1, sum(1 for c in s if c != ' ')))
    ref = sum(refs) / len(refs)
    best = max(run(lm, words, I, random.Random(r)) for r in range(R))
    bctl = max(run(lm, ctrl, I, random.Random(r)) for r in range(R))
    pt = ' '.join(''.join(lm.alpha[best[1][g] - 1] for g in w) for w in words)
    print(f'{lang} |A|={len(alpha)} real={ref:.3f} solve={best[0]/n:.3f} ctrl={bctl[0]/n:.3f} '
          f'gain={(best[0]-bctl[0])/n:.3f} frac={(best[0]/n - bctl[0]/n)/(ref - bctl[0]/n):.2f}', flush=True)
    print('   ', pt[:260], flush=True)
