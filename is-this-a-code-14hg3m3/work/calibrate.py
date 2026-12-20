# Planted English mono-substitution controls (723 letters) at several noise rates; also shuffled-plant nulls.
import sys, os, random, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__)); SOL = sys.argv[1]; SC = __import__('tempfile').gettempdir()
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "corpus_test", "pg1900_typee.txt")).read()
letters = ''.join(c for c in src.lower() if 'a' <= c <= 'z')
def solve(ct, tag, R='8'):
    f = f"{SC}/{tag}.ct"; open(f, 'w').write(' '.join(map(str, ct))); out = f + '.out'
    subprocess.run([SOL, os.path.join(HERE, 'lm4.bin'), f, '300000', R, '5', '20', '0.5', out], capture_output=True)
    best = max((l.split() for l in open(out)), key=lambda v: float(v[0])); return float(best[0]), best[2]
res = []
for noise in [0.0, 0.05, 0.1, 0.2, 0.3, 0.4]:
    for seed in (101, 102, 103):
        rng = random.Random(seed); st = rng.randrange(10000, len(letters) - 724); pt = letters[st:st + 723]
        L = sorted(set(pt)); perm = list(range(len(L))); rng.shuffle(perm); key = {c: perm[i] for i, c in enumerate(L)}
        ct = [key[c] if rng.random() >= noise else rng.randrange(len(L)) for c in pt]
        sc, dec = solve(ct, f'cal_{noise}_{seed}')
        acc = sum(a == b for a, b in zip(dec, pt)) / len(pt)
        sh = list(ct); rng.shuffle(sh); nsc, _ = solve(sh, f'calnull_{noise}_{seed}', R='4')
        res.append(dict(noise=noise, seed=seed, score=sc, accuracy=round(acc, 3), shuffled_null=nsc))
        print(f"noise {noise:.2f} seed {seed}: score {sc:.4f} acc {acc:.3f} | shuffled {nsc:.4f}", flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'results', 'plant_calibration.json'), 'w'), indent=1)
