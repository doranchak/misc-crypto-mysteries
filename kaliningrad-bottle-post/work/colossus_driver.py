"""Run Colossus transposition solvers (German quadgrams) on the bottle-post blocks and
on shuffled-letter nulls of the same blocks. Results -> colossus_results.json.
Usage: python3 colossus_driver.py <colossus_binary> <workdir> [njobs]"""
import json, os, random, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import blocks, ct

BIN, WD = sys.argv[1], sys.argv[2]
NJOBS = int(sys.argv[3]) if len(sys.argv) > 3 else 12
C = '/Users/doranchak/projects/github/colossus'
QUAD = f'{C}/ngram_data/german/german_quadgrams.txt'
STD = ['-ngramsize', '4', '-ngramfile', QUAD, '-logprob']
NNULL = 2

secs = blocks.section_letters()
TARGETS = {f'B{i+1}': s.upper() for i, s in enumerate(secs[:6])}
TARGETS['ALL'] = ct.stream().upper()

def jobs_for(name, text):
    L = len(text)
    J = [
        ('transcol', ['-mincols', '2', '-maxcols', '24', '-readdir', 'both', '-nrestarts', '40', '-nhillclimbs', '5000']),
        ('railfence', ['-maxcols', '30']),
        ('route', []),
        ('amsco', ['-mincols', '3', '-maxcols', '16', '-nrestarts', '40', '-nhillclimbs', '5000']),
        ('myszkowski', ['-nrestarts', '40', '-nhillclimbs', '5000']),
        ('redefence', ['-maxcols', '12', '-nrestarts', '20', '-nhillclimbs', '3000']),
        ('transperoffset', ['-nrestarts', '200', '-nhillclimbs', '2000']),
        ('transcol2', ['-mincols', '3', '-maxcols', '14', '-nrestarts', '60', '-nhillclimbs', '5000']),
    ]
    if L == 169:
        J += [('nihilist', ['-nrestarts', '100', '-nhillclimbs', '5000']),
              ('transcol-l', ['-mincols', '13', '-maxcols', '13', '-readdir', 'both', '-nrestarts', '40', '-nhillclimbs', '8000']),
              ('routecol', ['-nrestarts', '40', '-nhillclimbs', '8000'])]
    if name == 'ALL':
        J = [j for j in J if j[0] in ('transcol', 'railfence', 'route', 'amsco', 'transperoffset', 'myszkowski')]
    return J

def run(job):
    typ, extra, tag, text = job
    fn = os.path.join(WD, f'in_{tag}.txt')
    with open(fn, 'w') as f: f.write(text + '\n')
    cmd = [BIN, '-type', typ, '-cipher', fn] + STD + extra
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=1800, cwd=WD)
        out = p.stdout
    except subprocess.TimeoutExpired:
        out = ''
    best = None
    for ln in out.splitlines():
        if ln.startswith('>>>'):
            parts = [x.strip() for x in ln[3:].split(',')]
            try:
                sc = float(parts[0])
            except ValueError:
                continue
            if best is None or sc > best[0]:
                best = (sc, parts[-1])
    with open(os.path.join(WD, f'log_{tag}_{typ}.txt'), 'w') as f: f.write(out)
    return {'tag': tag, 'type': typ, 'score': best[0] if best else None,
            'plain': best[1] if best else None, 'secs': round(time.time() - t0, 1)}

if __name__ == '__main__':
    rnd = random.Random(7)
    jobs = []
    for name, text in TARGETS.items():
        variants = [(name, text)] + [(f'{name}_null{k}', ''.join(rnd.sample(text, len(text)))) for k in range(NNULL)]
        for tag, t in variants:
            for typ, extra in jobs_for(name, t):
                jobs.append((typ, extra, tag, t))
    print(len(jobs), 'jobs', flush=True)
    res = []
    with ThreadPoolExecutor(NJOBS) as ex:
        for r in ex.map(run, jobs):
            res.append(r)
            print(r['tag'], r['type'], r['score'], r['secs'], flush=True)
    json.dump(res, open(os.path.join(WD, 'colossus_results.json'), 'w'), indent=1)
