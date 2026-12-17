"""Split isomorph clusters into clean windows (value map A[k] -> B[k+s] is a partial
bijection, >= 2 repeat pairs inside), then rerun exact GF(83) chaining.
In every group-autokey cipher (incl. S83 decks) identical plaintext gives a fixed
relabeling, so a clean window is the most that can share plaintext."""
import sys, os, json, itertools, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chain_robust as R, chain_gf83 as G, alignments as AL
from noita import load
HERE = os.path.dirname(os.path.abspath(__file__))

def clean_windows(r, M, minpairs=2):
    A, B, s = M[r['a']], M[r['b']], r['shift']
    lo = min(i for i, j in r['pairs'] if j - i <= 20) ; hi = max(j for i, j in r['pairs'] if j - i <= 20)
    pos = [k for k in range(lo, hi + 1) if 0 <= k + s < len(B)]
    wins = []
    for a in range(len(pos)):
        f, g = {}, {}; b = a
        while b < len(pos):
            x, y = A[pos[b]], B[pos[b] + s]
            if (x in f and f[x] != y) or (y in g and g[y] != x): break
            f[x] = y; g[y] = x; b += 1
        u, v = pos[a], pos[b - 1]
        np_ = sum(1 for i, j in r['pairs'] if u <= i and j <= v)
        if np_ >= minpairs: wins.append((v - u, u, v, np_))
    chosen = []
    for L, u, v, np_ in sorted(wins, reverse=True):
        if all(v < cu or u > cv for _, cu, cv, _ in chosen): chosen.append((L, u, v, np_))
    out = []
    for L, u, v, np_ in chosen:
        out.append(dict(a=r['a'], b=r['b'], shift=s, pairs=[p for p in r['pairs'] if u <= p[0] and p[1] <= v],
                        cov=list(range(u, v + 1)), span=[u, v]))
    return out

def windows_for(iso, M):
    w = []
    for r in iso: w += clean_windows(r, M)
    return sorted(w, key=lambda r: -len(r['pairs']))

if __name__ == '__main__':
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    out = {}
    Mp = G.planted_ctak()
    saved = dict(AL.M); AL.M.clear(); AL.M.update(Mp); _, isoP = AL.build(); AL.M.clear(); AL.M.update(saved)
    wP = windows_for(isoP, Mp)
    kept, skipped = R.greedy(wP, Mp); planted_kept, planted_skipped = len(kept), [R.lab(c) for c in skipped]
    print('PLANTED windows', len(wP), '| all:', R.analyse(wP, Mp)['verdict'], '| greedy kept', len(kept), 'skipped', [R.lab(c) for c in skipped])
    M = load()
    iso = json.load(open(os.path.join(HERE, 'alignments.json')))['isomorph']
    w = windows_for(iso, M)
    print('EYES clean windows:', len(w))
    for c in w: print('   ', R.lab(c), 'len', len(c['cov']), 'pairs', len(c['pairs']))
    a = R.analyse(w, M); print('EYES all windows:', a['verdict'], 'merged', a.get('merged'), 'zero', a.get('zero'))
    kept, skipped = R.greedy(w, M)
    print('EYES greedy kept', len(kept), 'of', len(w), '| skipped', [R.lab(c) for c in skipped])
    t0 = time.time(); k, found = R.exhaustive(w, M, K)
    print('EYES exhaustive min deletions', k, 'n solutions', len(found), '%.0fs' % (time.time() - t0))
    for f in found[:20]: print('   drop', f)
    out = dict(planted=dict(windows=len(wP), kept=planted_kept, skipped=planted_skipped), windows=[R.lab(c) for c in w],
               all=a['verdict'], greedy_kept=[R.lab(c) for c in kept], greedy_skipped=[R.lab(c) for c in skipped],
               min_drop=k, solutions=found[:100], K=K)
    json.dump(out, open(os.path.join(HERE, 'chain_clean.json'), 'w'), indent=1)
