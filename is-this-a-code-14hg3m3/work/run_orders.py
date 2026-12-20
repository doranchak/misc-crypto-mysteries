# Mono solver on alternative reading orders (reversed, boustrophedon, each line reversed); scores only
import sys, os, random, subprocess, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from variants import group, PAIRS, MERGE
from load import load
HERE = os.path.dirname(os.path.abspath(__file__)); SOL = sys.argv[1]; SC = __import__('tempfile').gettempdir()
L = load()
def build(order):
    lines = [[MERGE.get(g, g) for g in L[k]] for k in sorted(L)]
    if order == 'reversed': seq = [g for ln in lines for g in ln][::-1]
    elif order == 'boustrophedon': seq = [g for i, ln in enumerate(lines) for g in (ln if i % 2 == 0 else ln[::-1])]
    elif order == 'lines-reversed': seq = [g for ln in lines for g in ln[::-1]]
    else: seq = [g for ln in lines for g in ln]
    # group pairs in reading direction (pair order reversed when line reversed)
    rules = [PAIRS[p] for p in ['kk', 'bb', 'ss']] + [('ㅣ', 'ㅓ', 'ㅔ') if order in ('reversed', 'lines-reversed') else PAIRS['e']]
    seq = group(seq, rules)
    return ['ㄲ' if g == 'ㄱ' else g for g in seq]
def run(seq, tag, R='8'):
    ids = {}; ints = [ids.setdefault(g, len(ids)) for g in seq]
    ctf = f"{SC}/{tag}.ct"; open(ctf, 'w').write(' '.join(map(str, ints)))
    out = os.path.join(HERE, '..', 'results', 'solver', f'{tag}.out')
    subprocess.run([SOL, os.path.join(HERE, 'lm4.bin'), ctf, '300000', R, '9', '20', '0.5', out], capture_output=True)
    return max(float(l.split()[0]) for l in open(out))
res = {}
for order in ['forward', 'reversed', 'boustrophedon', 'lines-reversed']:
    s = build(order); r = run(s, 'order_' + order)
    nl = []
    for k in range(3):
        t = list(s); random.Random(50 + k).shuffle(t); nl.append(run(t, f'order_{order}_null{k}', R='4'))
    res[order] = dict(real=r, nulls=nl)
    print(f"{order:15s} n={len(s)} real {r:.4f} nulls {[round(x,4) for x in nl]}", flush=True)
json.dump(res, open(os.path.join(HERE, '..', 'results', 'order_scores.json'), 'w'), indent=1)
