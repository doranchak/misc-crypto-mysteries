# Planted-cipher control: English passage -> random homophonic key with NS symbols -> solver; report accuracy only
import sys, random, subprocess, os
HERE = os.path.dirname(os.path.abspath(__file__))
SOLVER = sys.argv[1]; n = int(sys.argv[2]); noise = float(sys.argv[3]); seed = int(sys.argv[4])
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus_test", "pg1900_typee.txt")).read()
letters = ''.join(c for c in src.lower() if 'a' <= c <= 'z')
rng = random.Random(seed); st = rng.randrange(10000, len(letters) - n - 1)
pt = letters[st:st + n]
# 27 symbols: 26 letters + an extra homophone for e
syms = list(range(27)); rng.shuffle(syms)
key = {chr(97 + i): [syms[i]] for i in range(26)}; key['e'].append(syms[26])
ct = []
for ch in pt:
    s = rng.choice(key[ch])
    if rng.random() < noise: s = rng.randrange(27)
    ct.append(s)
tmp = __import__('os').path.join(__import__('tempfile').gettempdir(), f"plant_{seed}.ct")
open(tmp, 'w').write(' '.join(map(str, ct)))
out = tmp + '.out'
t0 = sys.argv[5] if len(sys.argv) > 5 else '20'
r = subprocess.run([SOLVER, os.path.join(HERE, 'lm4.bin'), tmp, os.environ.get('IT','300000'), os.environ.get('RS','6'), str(seed), t0, '0.5', out], capture_output=True, text=True)
best = max((l.split() for l in open(out)), key=lambda v: float(v[0]))
acc = sum(a == b for a, b in zip(best[2], pt)) / n
truescore = None
print(f"n={n} noise={noise} seed={seed} best/char={best[0]} letter-accuracy={acc:.3f}")
