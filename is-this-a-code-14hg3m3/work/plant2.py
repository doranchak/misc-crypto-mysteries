# Planted mono control with K symbol types (letters merged if K<26), optional noise; prints accuracy only
import sys, random, subprocess, os, collections
HERE = os.path.dirname(os.path.abspath(__file__))
SOLVER, n, noise, seed, t0 = sys.argv[1], int(sys.argv[2]), float(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus_test", "pg1900_typee.txt")).read()
letters = ''.join(c for c in src.lower() if 'a' <= c <= 'z')
rng = random.Random(seed); st = rng.randrange(10000, len(letters) - n - 1); pt = letters[st:st + n]
L = sorted(set(pt)); perm = list(range(len(L))); rng.shuffle(perm); key = {c: perm[i] for i, c in enumerate(L)}
ct = [key[c] if rng.random() >= noise else rng.randrange(len(L)) for c in pt]
tmp = __import__('os').path.join(__import__('tempfile').gettempdir(), f"plantm_{seed}.ct"); open(tmp, 'w').write(' '.join(map(str, ct)))
out = tmp + '.out'
subprocess.run([SOLVER, os.path.join(HERE, 'lm4.bin'), tmp, os.environ.get('IT', '200000'), os.environ.get('RS', '8'), str(seed), t0, '0.5', out], capture_output=True)
best = max((l.split() for l in open(out)), key=lambda v: float(v[0]))
acc = sum(a == b for a, b in zip(best[2], pt)) / n
print(f"n={n} types={len(L)} noise={noise} seed={seed} best/char={best[0]} acc={acc:.3f}")
