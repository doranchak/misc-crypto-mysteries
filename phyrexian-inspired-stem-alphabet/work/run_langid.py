# For every language model: solve the glyph text, a shuffled copy (null) and the model's own held-out
# control passage; z = (real - null) / (control - null). The true language should give z near 1.
# Usage: python run_langid.py LMDIR SOLVER CIPHER OUTDIR [restarts] [iters] [names...]
import sys, os, json, subprocess, random, re
LM, SOLVER, CIPHER, OUT = sys.argv[1:5]
R = sys.argv[5] if len(sys.argv) > 5 else '6'
IT = sys.argv[6] if len(sys.argv) > 6 else '3000000'
only = set(sys.argv[7:])
os.makedirs(OUT, exist_ok=True)
models = json.load(open(os.path.join(LM, 'models.json')))
nums = open(CIPHER).read().split()
rnd = random.Random(12345); sh = nums[:]; rnd.shuffle(sh)
nullfn = os.path.join(OUT, 'null.txt'); open(nullfn, 'w').write(' '.join(sh) + '\n')
resfn = os.path.join(OUT, 'langid.jsonl')
done = set()
if os.path.exists(resfn):
    for ln in open(resfn): done.add(json.loads(ln)['name'])

def solve(cfn, m, tag):
    of = os.path.join(OUT, '%s.%s.txt' % (m['name'], tag))
    subprocess.run([SOLVER, cfn, os.path.join(LM, m['name'] + '.bin'), '-n', str(m['n']), '-A', str(m['A']),
                    '-factor', '50', '-ew', '1', '-r', R, '-iters', IT, '-t', '8', '-out', of, '-q'],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t = open(of).read().split('\n')
    return float(t[0].split()[3]), t[1][6:]

for m in models:
    if only and m['name'] not in only: continue
    if m['name'] in done: continue
    real, rp = solve(CIPHER, m, 'real')
    null, _ = solve(nullfn, m, 'null')
    ctrl, cp = solve(os.path.join(LM, m['name'] + '.ctrl'), m, 'ctrl')
    truth = open(os.path.join(LM, m['name'] + '.ctrl.plain')).read()
    acc = sum(a == b for a, b in zip(cp, truth)) / len(truth) if m['A'] == 26 else None
    z = (real - null) / (ctrl - null) if ctrl != null else 0
    rec = {'name': m['name'], 'n': m['n'], 'A': m['A'], 'train': m['train'], 'real': real, 'null': null, 'ctrl': ctrl,
           'ctrl_acc': acc, 'z': round(z, 3), 'plain': rp[:120]}
    open(resfn, 'a').write(json.dumps(rec) + '\n')
    print('%-16s n=%d z=%.3f real=%.0f null=%.0f ctrl=%.0f acc=%s  %s' % (m['name'], m['n'], z, real, null, ctrl,
          '%.2f' % acc if acc is not None else '-', rp[:70]), flush=True)
