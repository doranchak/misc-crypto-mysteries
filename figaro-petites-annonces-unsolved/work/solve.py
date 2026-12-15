"""solve.py: wrapper around gsa for Figaro notices.
usage: python3 solve.py [--lm work/fr_fig.bin] [--mode inj|hom] [--R 16] [--it 200000] [--fixed ''] [--nums] [--null 0]
                        [--wordsep REGEX] [--fold] TEXT...
Chars mode: every [a-z0-9] char (case folded) is a cipher symbol unless listed in --fixed; anything else = word break.
Nums mode: integers are symbols; --wordsep regex marks word breaks between numbers (default: anything but '.' or ',')."""
import sys, re, subprocess, argparse, os, collections, concurrent.futures as cf
ap = argparse.ArgumentParser()
ap.add_argument('--lm', default=None)
ap.add_argument('--mode', default='inj'); ap.add_argument('--R', type=int, default=16); ap.add_argument('--it', type=int, default=200000)
ap.add_argument('--fixed', default=''); ap.add_argument('--nums', action='store_true'); ap.add_argument('--null', type=float, default=0)
ap.add_argument('--wordsep', default=None); ap.add_argument('--tscale', type=float, default=1.0); ap.add_argument('--show', type=int, default=3)
ap.add_argument('--nospace', action='store_true')
ap.add_argument('text', nargs='+')
a = ap.parse_args()
if a.lm is None: a.lm = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'fr_fig_nosp.bin' if a.nospace else 'fr_fig.bin')
text = '\n'.join(a.text)
toks = []  # list of (kind, value): 'sym' value string, 'fix' letter, 'sep'
if a.nums:
    sep = re.compile(a.wordsep or r'[^\d.,]+|[ ]')
    parts = re.split(r'(\d+)', text)
    for i, p in enumerate(parts):
        if i % 2 == 1: toks.append(('sym', p))
        elif sep.search(p) or '\n' in p: toks.append(('sep', None))
else:
    for ch in text:
        c = ch.lower()
        if re.match(r'[a-z0-9]', c):
            toks.append(('fix', c) if c in a.fixed else ('sym', c))
        else: toks.append(('sep', None))
syms = sorted({v for k, v in toks if k == 'sym'}, key=lambda s: (len(s), s))
sid = {s: i for i, s in enumerate(syms)}
if len(syms) > 128: sys.exit('too many symbols')
out = []
for k, v in toks:
    if k == 'sym': out.append(str(sid[v]))
    elif k == 'fix': out.append('=' + v)
    else:
        if out and out[-1] != '|' and not a.nospace: out.append('|')
import tempfile
tf = tempfile.NamedTemporaryFile('w', delete=False, suffix='.txt', dir=os.environ.get('TMPDIR', '/tmp')); tf.write(' '.join(out)); tf.close()
exe = os.path.join(os.path.dirname(__file__), 'gsa')
def run(seed):
    r = subprocess.run([exe, a.lm, tf.name, a.mode, '1', str(a.it), str(seed), str(a.tscale), str(a.null)], capture_output=True, text=True)
    return r.stdout.strip()
with cf.ThreadPoolExecutor(8) as ex: res = list(ex.map(run, range(1, a.R + 1)))
os.unlink(tf.name)
best = []
for line in res:
    p = line.split(); sc = float(p[0]); pc = float(p[1]); key = {int(x.split(':')[0]): x.split(':')[1] for x in p[2:]}
    best.append((sc, pc, key))
best.sort(key=lambda x: -x[0])
def dec(key):
    s = []
    for k, v in toks:
        if k == 'sym': L = key[sid[v]]; s.append('' if L == '_' else L)
        elif k == 'fix': s.append(v.upper())
        else: s.append(' ')
    return re.sub(' +', ' ', ''.join(s)).strip()
seen = set(); shown = 0
cnt = collections.Counter(v for k, v in toks if k == 'sym')
for sc, pc, key in best:
    d = dec(key)
    if d in seen: continue
    seen.add(d); shown += 1
    print(f'{sc:.2f} {pc:.3f} [{sum(1 for b in best if dec(b[2]) == d)}/{len(best)}]')
    print('  key:', ' '.join(f'{s}={key[sid[s]]}' for s in sorted(syms, key=lambda s: -cnt[s])))
    print('  ', d)
    if shown >= a.show: break
