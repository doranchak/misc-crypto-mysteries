import sys, random, time; sys.path.insert(0, '.')
from common import *
from monosub_csp import *
top, web2 = load_dicts(); corpus = load_corpus(); rnd = random.Random(2)
for pt in english_samples(corpus, 3, seed=8):
    p = list(A); rnd.shuffle(p); key = dict(zip(A, p))
    ct = [''.join(key[c] for c in w) for w in pt]
    t = time.time(); c = candidates(ct, top)
    sols, to = solve_timed(ct, c, set(), 2000, 60)
    found = any([s[i] for i in range(len(pt))] == pt for s in sols)
    print(len(sols), 'solutions', 'timeout' if to else '', 'true plaintext among them:', found, round(time.time()-t,1), 's', flush=True)
