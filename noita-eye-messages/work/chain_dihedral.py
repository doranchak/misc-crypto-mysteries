"""Dihedral family (D166): copies related by pos(y) = a*pos(x) + d with a in {+1,-1}.
Depth-first search over a per clean window (strongest first) with exact GF(83)
consistency; reports the longest consistent prefix and how many windows can be kept."""
import sys, os, json, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain_gf83 as G, chain_clean as C, chain_robust as R, alignments as AL
from noita import load
HERE = os.path.dirname(os.path.abspath(__file__)); P = 83

def consistent(wins, signs, M):
    eqs = []; syms = set()
    for ci, (w, a) in enumerate(zip(wins, signs)):
        A, B, s = M[w['a']], M[w['b']], w['shift']
        for k in w['cov']:
            if 0 <= k + s < len(B): eqs.append((A[k], B[k + s], ci, a)); syms.update((A[k], B[k + s]))
    syms = sorted(syms); idx = {v: i for i, v in enumerate(syms)}; n = len(syms); rows = []
    for x, y, ci, a in eqs:
        row = collections.defaultdict(int); row[idx[y]] += 1; row[idx[x]] -= a; row[n + ci] -= 1
        rows.append({k: v % P for k, v in row.items() if v % P})
    basis = G.nullspace(rows, n + len(wins))
    sig = collections.defaultdict(int)
    for i in range(n): sig[tuple(b[i] for b in basis)] += 1
    if any(v > 1 for v in sig.values()): return False
    return all(any(b[n + ci] for b in basis) for ci in range(len(wins)) if signs[ci] == 1)

def greedy_signs(wins, M, budget=150):
    kept, signs, t0 = [], [], time.time()
    for w in wins:
        for a in (1, -1):
            if consistent(kept + [w], signs + [a], M):
                kept.append(w); signs.append(a); break
        if time.time() - t0 > budget: break
    return kept, signs

if __name__ == '__main__':
    Mp = G.planted_ctak()
    saved = dict(AL.M); AL.M.clear(); AL.M.update(Mp); _, isoP = AL.build(); AL.M.clear(); AL.M.update(saved)
    wP = C.windows_for(isoP, Mp)
    kP, sP = greedy_signs(wP, Mp)
    print('PLANTED: kept %d of %d windows, signs %s' % (len(kP), len(wP), sP))
    M = load()
    w = C.windows_for(json.load(open(os.path.join(HERE, 'alignments.json')))['isomorph'], M)
    k, s = greedy_signs(w, M)
    print('EYES dihedral greedy: kept %d of %d windows, signs %s' % (len(k), len(w), s))
    print('   kept:', [R.lab(x) for x in k])
    json.dump(dict(planted_kept=len(kP), planted_n=len(wP), kept=len(k), n=len(w), labels=[R.lab(x) for x in k], signs=s),
              open(os.path.join(HERE, 'chain_dihedral.json'), 'w'), indent=1)
