"""Robust GF(83) chaining: per-pair coverage, greedy maximal consistent subset, and
exhaustive deletion of up to K clusters. Planted CTAK control first."""
import sys, os, json, itertools, random, re, time, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain_gf83 as G, alignments as AL
from noita import load, NAMES
HERE = os.path.dirname(os.path.abspath(__file__))
P = 83

def coverage(r):
    cov = set()
    for i, j in r['pairs']:
        if j - i <= 20: cov.update(range(i, j + 1))
    return sorted(cov)

def build(clusters, M):
    eqs = []; syms = set()
    for ci, c in enumerate(clusters):
        A, B, s = M[c['a']], M[c['b']], c['shift']
        for k in c['cov']:
            if 0 <= k + s < len(B):
                eqs.append((A[k], B[k + s], ci)); syms.update((A[k], B[k + s]))
    syms = sorted(syms); idx = {v: i for i, v in enumerate(syms)}; n = len(syms); rows = []
    for x, y, ci in eqs:
        row = collections.defaultdict(int); row[idx[y]] += 1; row[idx[x]] -= 1; row[n + ci] -= 1
        rows.append({k: v % P for k, v in row.items() if v % P})
    return rows, n + len(clusters), syms, n

def analyse(clusters, M):
    if not clusters: return dict(verdict='consistent', null_dim=0)
    rows, ncols, syms, n = build(clusters, M)
    basis = G.nullspace(rows, ncols)
    sig = collections.defaultdict(list)
    for i in range(n): sig[tuple(b[i] for b in basis)].append(syms[i])
    feq = [g for g in sig.values() if len(g) > 1]
    fz = [ci for ci in range(len(clusters)) if all(b[n + ci] == 0 for b in basis)]
    ok = not feq and not fz
    return dict(verdict='consistent' if ok else 'contradiction', n_symbols=n, null_dim=len(basis),
                merged=sum(len(g) for g in feq), zero=len(fz), basis=basis, syms=syms, n=n)

def prep(iso):
    for r in iso: r['cov'] = coverage(r)
    return sorted(iso, key=lambda r: -len(r['pairs']))

def greedy(iso, M):
    kept = []; skipped = []
    for r in iso:
        if analyse(kept + [r], M)['verdict'] == 'consistent': kept.append(r)
        else: skipped.append(r)
    return kept, skipped

def lab(c): return '%s->%s%+d@%d' % (c['a'], c['b'], c['shift'], c['cov'][0])

def exhaustive(iso, M, K):
    found = []
    for k in range(0, K + 1):
        for drop in itertools.combinations(range(len(iso)), k):
            sub = [c for i, c in enumerate(iso) if i not in drop]
            if analyse(sub, M)['verdict'] == 'consistent': found.append([lab(iso[i]) for i in drop])
        if found: return k, found
    return None, []

if __name__ == '__main__':
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    out = {}
    # planted control
    Mp = G.planted_ctak()
    saved = dict(AL.M); AL.M.clear(); AL.M.update(Mp); _, isoP = AL.build(); AL.M.clear(); AL.M.update(saved)
    isoP = prep(isoP)
    kept, skipped = greedy(isoP, Mp)
    print('PLANTED: all consistent?', analyse(isoP, Mp)['verdict'], '| greedy kept', len(kept), 'skipped', [lab(c) for c in skipped])
    out['planted'] = dict(n=len(isoP), greedy_kept=len(kept), greedy_skipped=[lab(c) for c in skipped])
    M = load()
    iso = prep(json.load(open(os.path.join(HERE, 'alignments.json')))['isomorph'])
    r = analyse(iso, M); print('EYES all:', r['verdict'], 'merged', r['merged'], 'zero', r['zero'])
    kept, skipped = greedy(iso, M)
    print('EYES greedy kept', len(kept), 'skipped', [lab(c) for c in skipped])
    out['eyes_greedy'] = dict(kept=[lab(c) for c in kept], skipped=[lab(c) for c in skipped])
    t0 = time.time(); k, found = exhaustive(iso, M, K)
    print('EYES exhaustive: minimum deletions', k, 'solutions', len(found), 'time %.0fs' % (time.time() - t0))
    for f in found[:30]: print('   drop', f)
    out['eyes_exhaustive'] = dict(K=K, min_drop=k, solutions=found[:200])
    json.dump(out, open(os.path.join(HERE, 'chain_robust.json'), 'w'), indent=1)
