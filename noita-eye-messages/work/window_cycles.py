"""Per clean window: the copy map f: A[k] -> B[k+s]. In the cyclic family f is part of
one 83-cycle (rho^d), so it can contain no closed loop shorter than 83. Count loops."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain_clean as C, chain_robust as R, chain_gf83 as G, alignments as AL
from noita import load
HERE = os.path.dirname(os.path.abspath(__file__))

def loops(win, M):
    A, B, s = M[win['a']], M[win['b']], win['shift']
    f = {A[k]: B[k + s] for k in win['cov']}
    cyc, seen = [], set()
    for x in f:
        if x in seen: continue
        path, y = [], x
        while y in f and y not in path:
            path.append(y); y = f[y]
        if y in path:
            c = path[path.index(y):]
            if not (set(c) & seen): cyc.append(c)
        seen.update(path)
    return f, cyc

def report(M, wins, tag):
    rows = []
    for w in wins:
        f, cyc = loops(w, M)
        alone = R.analyse([w], M)['verdict']
        rows.append(dict(win=R.lab(w), length=len(w['cov']), pairs=len(w['pairs']), mapped=len(f),
                         loops=[len(c) for c in cyc], fixed=sum(1 for c in cyc if len(c) == 1), alone=alone))
    n_bad = sum(1 for r in rows if r['alone'] != 'consistent')
    print(tag, 'windows', len(rows), 'contradict on their own:', n_bad)
    return rows, n_bad

if __name__ == '__main__':
    M = load()
    wins = C.windows_for(json.load(open(os.path.join(HERE, 'alignments.json')))['isomorph'], M)
    rows, nb = report(M, wins, 'EYES')
    for r in rows: print('  %-16s len %2d pairs %d loops %s %s' % (r['win'], r['length'], r['pairs'], r['loops'], r['alone']))
    Mp = G.planted_ctak()
    saved = dict(AL.M); AL.M.clear(); AL.M.update(Mp); _, isoP = AL.build(); AL.M.clear(); AL.M.update(saved)
    rowsP, nbP = report(Mp, C.windows_for(isoP, Mp), 'PLANTED CTAK')
    # pairwise: which window pairs contradict jointly
    bad_pairs = []
    good = [w for w, r in zip(wins, rows) if r['alone'] == 'consistent']
    for i in range(len(good)):
        for j in range(i + 1, len(good)):
            if R.analyse([good[i], good[j]], M)['verdict'] != 'consistent': bad_pairs.append((R.lab(good[i]), R.lab(good[j])))
    print('windows consistent alone:', len(good), '; pairs of them that contradict jointly:', len(bad_pairs), 'of', len(good)*(len(good)-1)//2)
    json.dump(dict(rows=rows, n_bad=nb, planted_bad=nbP, planted_n=len(rowsP), good=len(good), bad_pairs=bad_pairs),
              open(os.path.join(HERE, 'window_cycles.json'), 'w'), indent=1)
