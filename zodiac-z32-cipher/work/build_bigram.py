"""Word-bigram table for the solver: cache/dict2.txt (WORD lp_unigram lp_backoff) and
cache/bigram.bin (uint32 w1, uint32 w2, float32 lp) with
lp = ln(LAMBDA*c(w1 w2)/c(w1) + (1-LAMBDA)*p(w2)), lp_backoff = ln((1-LAMBDA)*p(w2)).
Counts: Gutenberg + OpenSubtitles (built for the Lima 1916 note)."""
import math, os, pickle, struct, sys
HERE = os.path.dirname(os.path.abspath(__file__)); C = os.path.join(HERE, 'cache')
PKL = sys.argv[1]
LAMBDA = float(os.environ.get("LAMBDA", "0.9"))
words = [l.split('\t') for l in open(os.path.join(C, 'dict.txt'))]
wid = {w: i for i, (w, _) in enumerate(words)}
lpu = [float(x) for _, x in words]
uni, bi = pickle.load(open(PKL, 'rb'))
with open(os.path.join(C, 'dict2.txt'), 'w') as f:
    for (w, x), u in zip(words, lpu):
        f.write(f'{w}\t{u:.4f}\t{math.log(1 - LAMBDA) + u:.4f}\n')
n = 0
with open(os.path.join(C, 'bigram.bin'), 'wb') as f:
    for (a, b), c in bi.items():
        A, B = a.upper(), b.upper()
        if c < 3 or A not in wid or B not in wid: continue
        ca = uni.get(a, 0)
        if ca <= 0: continue
        p = LAMBDA * min(1.0, c / ca) + (1 - LAMBDA) * math.exp(lpu[wid[B]])
        f.write(struct.pack('<IIf', wid[A], wid[B], math.log(p))); n += 1
print(n, 'bigrams')
