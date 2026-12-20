# Run the mono solver on each grouping variant and on shuffled nulls; print scores only
import sys, os, random, subprocess, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from variants import VARIANTS, variant
HERE = os.path.dirname(os.path.abspath(__file__))
SOL = sys.argv[1]; LM = os.path.join(HERE, 'lm4.bin'); SC = __import__('tempfile').gettempdir()
os.makedirs(os.path.join(HERE, '..', 'results', 'solver'), exist_ok=True)
res = {}
def run(seq, tag, R='8', it='300000'):
    ids = {}; ints = [ids.setdefault(g, len(ids)) for g in seq]
    ctf = f"{SC}/{tag}.ct"; open(ctf, 'w').write(' '.join(map(str, ints)))
    out = os.path.join(HERE, '..', 'results', 'solver', f'{tag}.out')
    subprocess.run([SOL, LM, ctf, it, R, '7', '20', '0.5', out], capture_output=True)
    best = max((l.split() for l in open(out)), key=lambda v: float(v[0]))
    return float(best[0])
for name, kw in VARIANTS.items():
    if name.startswith('G'): continue
    seq = variant(**kw)
    real = run(seq, name)
    nulls = []
    for k in range(4):
        t = list(seq); random.Random(k).shuffle(t); nulls.append(run(t, f'{name}_null{k}', R='4'))
    res[name] = dict(real=real, nulls=nulls)
    print(f"{name:20s} real {real:.4f}  shuffled-null {[round(x,4) for x in nulls]}", flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'results', 'variant_scores.json'), 'w'), indent=1)
