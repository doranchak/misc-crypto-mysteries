"""Run colossus transposition solvers on L2, L3, L2+L3, L3+L2 and shuffled nulls.
Usage: python3.11 colossus_battery.py <colossus_bin> <workdir> <out.json> [njobs]"""
import json, os, random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
BIN, WD, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
NJ = int(sys.argv[4]) if len(sys.argv) > 4 else 8
C = '/Users/doranchak/projects/github/colossus'
STD = ['-ngramsize', '4', '-ngramfile', f'{C}/ngram_data/english/english_quadgrams.txt', '-logprob', '-dictionary', f'{C}/OxfordEnglishWords.txt']
L2 = "EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO"; L3 = "TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
TEXTS = {'L2': L2, 'L3': L3, 'L23': L2 + L3, 'L32': L3 + L2}
random.seed(7)
for k in list(TEXTS):
    s = list(TEXTS[k]); random.shuffle(s); TEXTS[k + '_null'] = ''.join(s)
JOBS = [
    ('transcol', ['-mincols', '2', '-maxcols', '15', '-readdir', 'both', '-nrestarts', '40', '-nhillclimbs', '5000']),
    ('transcol2', ['-mincols', '3', '-maxcols', '10', '-nrestarts', '80', '-nhillclimbs', '5000']),
    ('railfence', ['-maxcols', '25']),
    ('route', []),
    ('amsco', ['-mincols', '3', '-maxcols', '12', '-nrestarts', '40', '-nhillclimbs', '5000']),
    ('myszkowski', ['-nrestarts', '40', '-nhillclimbs', '5000']),
    ('redefence', ['-maxcols', '10', '-nrestarts', '30', '-nhillclimbs', '4000']),
    ('transperoffset', ['-nrestarts', '100', '-nhillclimbs', '2000']),
    ('transmatrix', ['-nrestarts', '200', '-nhillclimbs', '2000']),
]
def run(job):
    name, text, typ, extra = job
    fn = os.path.join(WD, f'in_{name}.txt')
    with open(fn, 'w') as f: f.write(text + '\n')
    cmd = [BIN, '-type', typ, '-cipher', fn] + STD + extra
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=900, cwd=WD)
        lines = [l for l in p.stdout.splitlines() if l.startswith('>>>')]
        if not lines: return dict(name=name, type=typ, err=f'rc={p.returncode}', secs=time.time()-t0)
        parts = [x.strip() for x in lines[-1][3:].split(',')]
        return dict(name=name, type=typ, score=float(parts[0]), plain=parts[-1], secs=round(time.time()-t0,1))
    except subprocess.TimeoutExpired:
        return dict(name=name, type=typ, err='timeout')
jobs = [(n, t, typ, ex) for n, t in TEXTS.items() for typ, ex in JOBS]
with ThreadPoolExecutor(NJ) as ex:
    res = list(ex.map(run, jobs))
json.dump(res, open(OUT, 'w'), indent=1)
for r in sorted(res, key=lambda r: (r['type'], r['name'])):
    print(r['type'], r['name'], r.get('score', r.get('err')))
