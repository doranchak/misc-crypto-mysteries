"""Run colossus transposition solvers on the 141-letter YouTube comment and on
shuffled-letter nulls, in parallel. Results -> colossus_results.json (+ logs in runs/).
Usage: python3 colossus_driver.py <colossus_binary> [njobs]
"""
import json, os, random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor

BIN = sys.argv[1]
NJOBS = int(sys.argv[2]) if len(sys.argv) > 2 else 16
HERE = os.path.dirname(os.path.abspath(__file__))
WD = os.path.join(HERE, 'runs'); os.makedirs(WD, exist_ok=True)
C = '/Users/doranchak/projects/github/colossus'
QUAD = f'{C}/ngram_data/english/english_quadgrams.txt'
DICT = f'{C}/OxfordEnglishWords.txt'
CT = open(os.path.join(HERE, 'ct.txt')).read().replace(' ', '').strip()
NNULL = 3

def variants(s):
    return {'s141': s, 'p144': s + 'XXX', 'p147': s + 'XXXXXX', 'p150': s + 'X' * 9,
            'p142': s + 'X', 'p143': s + 'XX', 'm140': s[:-1]}

STD = ['-ngramsize', '4', '-ngramfile', QUAD, '-logprob', '-dictionary', DICT]
JOBS = [
    ('transcol 2-24 both dirs', 'transcol', 's141', ['-mincols', '2', '-maxcols', '24', '-readdir', 'both', '-nrestarts', '80', '-nhillclimbs', '8000']),
    ('double columnar (parallel climb)', 'transcol2', 's141', ['-mincols', '3', '-maxcols', '12', '-nrestarts', '150', '-nhillclimbs', '8000']),
    ('double columnar (D&C IDP)', 'dcol', 's141', ['-mincols', '3', '-maxcols', '15', '-nrestarts', '60', '-nhillclimbs', '8000']),
    ('columnar + row-track L, 141 as 3x47', 'transcol-l', 's141', ['-mincols', '3', '-maxcols', '47', '-readdir', 'both', '-nrestarts', '40', '-nhillclimbs', '10000']),
    ('columnar + row-track L, 144', 'transcol-l', 'p144', ['-mincols', '3', '-maxcols', '24', '-readdir', 'both', '-nrestarts', '40', '-nhillclimbs', '10000']),
    ('columnar + row-track L, 140', 'transcol-l', 'm140', ['-mincols', '3', '-maxcols', '20', '-readdir', 'both', '-nrestarts', '40', '-nhillclimbs', '10000']),
    ('route + column key chain, 144', 'routecol', 'p144', ['-nrestarts', '40', '-nhillclimbs', '8000']),
    ('route + column key chain, 140', 'routecol', 'm140', ['-nrestarts', '40', '-nhillclimbs', '8000']),
    ('route + column key chain, 150', 'routecol', 'p150', ['-nrestarts', '40', '-nhillclimbs', '8000']),
    ('tile 2x2, 144', 'tile', 'p144', ['-tile', '2', '2', '-nrestarts', '60', '-nhillclimbs', '10000']),
    ('tile 3x3, 144', 'tile', 'p144', ['-tile', '3', '3', '-nrestarts', '60', '-nhillclimbs', '10000']),
    ('rail fence', 'railfence', 's141', ['-maxcols', '30']),
    ('route (ACA routes)', 'route', 's141', []),
    ('route (ACA routes), 144', 'route', 'p144', []),
    ('route (ACA routes), 140', 'route', 'm140', []),
    ('AMSCO', 'amsco', 's141', ['-mincols', '3', '-maxcols', '16', '-nrestarts', '60', '-nhillclimbs', '8000']),
    ('Myszkowski', 'myszkowski', 's141', ['-nrestarts', '60', '-nhillclimbs', '8000']),
    ('Redefence', 'redefence', 's141', ['-maxcols', '14', '-nrestarts', '30', '-nhillclimbs', '6000']),
    ('Swagman, 144', 'swagman', 'p144', ['-nrestarts', '200', '-nhillclimbs', '6000']),
    ('turning grille 12x12 (3 pads)', 'grille', 'p144', ['-nrestarts', '300', '-nhillclimbs', '6000']),
    ('Nihilist transposition 12x12 (3 pads)', 'nihilist', 'p144', ['-nrestarts', '100', '-nhillclimbs', '6000']),
    ('Cadenus 150 (9 pads)', 'cadenus', 'p150', ['-nrestarts', '100', '-nhillclimbs', '6000']),
    ('K3-style double rotation', 'transmatrix', 's141', ['-nrestarts', '400', '-nhillclimbs', '2000']),
    ('decimation with offset', 'transperoffset', 's141', ['-nrestarts', '200', '-nhillclimbs', '2000']),
    ('free permutation (AZdecrypt-style)', 'transposition', 's141', ['-nrestarts', '1000', '-nhillclimbs', '8000']),
    ('period-column (Z340-style), 144', 'pcol', 'p144', ['-depth', '2']),
    ('period-column (Z340-style), 141', 'pcol', 's141', ['-depth', '2']),
    ('sequence transposition', 'st', 's141', ['-nrestarts', '40', '-nhillclimbs', '20000']),
    ('patristocrat sanity', 'patristocrat', 's141', ['-nrestarts', '60', '-nhillclimbs', '20000']),
]

def run(job):
    label, typ, var, extra, tag, text = job
    fn = os.path.join(WD, f'in_{tag}_{var}.txt')
    with open(fn, 'w') as f: f.write(text + '\n')
    cmd = [BIN, '-type', typ, '-cipher', fn] + STD + extra
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800, cwd=WD)
        out = p.stdout + p.stderr
    except subprocess.TimeoutExpired as e:
        out = (e.stdout or b'').decode() if isinstance(e.stdout, bytes) else (e.stdout or '')
        out += '\nTIMEOUT'
    dt = time.time() - t0
    log = os.path.join(WD, f'log_{typ}_{var}_{tag}.txt')
    open(log, 'w').write(' '.join(cmd) + '\n\n' + out)
    summ = [l for l in out.splitlines() if l.startswith('>>>')]
    score, pt = None, None
    if summ:
        f = [x.strip() for x in summ[-1][3:].split(',')]
        try: score = float(f[0])
        except ValueError: pass
        pt = f[-1]
    return dict(label=label, type=typ, variant=var, tag=tag, score=score, plaintext=pt,
                seconds=round(dt, 1), log=log, error=None if summ else (out.strip().splitlines()[-3:] if out.strip() else ['no output']))

if __name__ == '__main__':
    streams = {'real': CT}
    for i in range(NNULL):
        L = list(CT); random.Random(1000 + i).shuffle(L); streams[f'null{i}'] = ''.join(L)
    work = []
    for label, typ, var, extra in JOBS:
        for tag, s in streams.items():
            work.append((label, typ, var, extra, tag, variants(s)[var]))
    work.sort(key=lambda j: j[1] not in ('transposition', 'transcol2', 'dcol', 'grille', 'transcol-l'))
    res = []
    with ThreadPoolExecutor(NJOBS) as ex:
        for r in ex.map(run, work):
            res.append(r)
            print(f"{r['tag']:6s} {r['type']:15s} {r['variant']:6s} {str(r['score']):>8s} {r['seconds']:7.1f}s", flush=True)
    json.dump(res, open(os.path.join(HERE, 'colossus_results.json'), 'w'), indent=1)
