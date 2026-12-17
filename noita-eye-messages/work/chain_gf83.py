"""Exact alphabet chaining over GF(83) for the cyclic-group cipher family.

Model (ciphertext autokey / Alberti autokey / progressive alphabet over one keyed
83-letter cyclic order sigma): two copies of the same plaintext differ by a constant
shift d in sigma-order, so for every aligned position k of an isomorph cluster
    pos(B[k+s]) - pos(A[k]) - d_c = 0   (mod 83)
with unknown pos(v) for each ciphertext value and one unknown d_c per cluster.
The system is linear over the field GF(83). Constant pos with d=0 always solves it;
the cluster set is consistent with the family only if a solution exists with
  * d_c != 0 for every cluster (copies are not identical), and
  * pos values all distinct (sigma is a permutation).
We compute the null space and test those conditions; then we drop clusters one and
two at a time to see whether removing a few coincidental clusters rescues the model.
"""
import sys, os, json, itertools, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noita import load, NAMES

P = 83

def nullspace(rows, ncols):
    """rows: list of dict col->coef. Returns basis of null space (list of lists) mod P."""
    m = [[0]*ncols for _ in rows]
    for r, row in enumerate(rows):
        for c, v in row.items(): m[r][c] = v % P
    piv_cols = []; r = 0
    for c in range(ncols):
        pr = next((i for i in range(r, len(m)) if m[i][c]), None)
        if pr is None: continue
        m[r], m[pr] = m[pr], m[r]
        inv = pow(m[r][c], P - 2, P)
        m[r] = [(x * inv) % P for x in m[r]]
        for i in range(len(m)):
            if i != r and m[i][c]:
                f = m[i][c]; m[i] = [(a - f*b) % P for a, b in zip(m[i], m[r])]
        piv_cols.append(c); r += 1
        if r == len(m): break
    free = [c for c in range(ncols) if c not in piv_cols]
    basis = []
    for f in free:
        v = [0]*ncols; v[f] = 1
        for i, pc in enumerate(piv_cols):
            v[pc] = (-m[i][f]) % P
        basis.append(v)
    return basis

def build(clusters, M):
    """Equations from clusters. Returns rows, column count, symbol list, cluster cols."""
    eqs = []; syms = set()
    for ci, c in enumerate(clusters):
        A, B, s = M[c['a']], M[c['b']], c['shift']
        for k in range(c['span'][0], c['span'][1] + 1):
            if 0 <= k < len(A) and 0 <= k + s < len(B):
                x, y = A[k], B[k + s]
                eqs.append((x, y, ci)); syms.update((x, y))
    syms = sorted(syms); idx = {v: i for i, v in enumerate(syms)}
    n = len(syms); rows = []
    for x, y, ci in eqs:
        row = {}
        row[idx[y]] = (row.get(idx[y], 0) + 1) % P
        row[idx[x]] = (row.get(idx[x], 0) - 1) % P
        row[n + ci] = (row.get(n + ci, 0) - 1) % P
        rows.append({k: v for k, v in row.items() if v})
    return rows, n + len(clusters), syms, n

def analyse(clusters, M):
    """Consistent iff the null space forces no two distinct symbols to share a position
    and forces no cluster shift d to zero (then a generic solution gives the family a key)."""
    rows, ncols, syms, n = build(clusters, M)
    basis = nullspace(rows, ncols)
    sig = {}
    for i in range(n):
        sig.setdefault(tuple(b[i] for b in basis), []).append(syms[i])
    forced_eq = [g for g in sig.values() if len(g) > 1]
    forced_zero = [ci for ci in range(len(clusters)) if all(b[n + ci] == 0 for b in basis)]
    res = dict(n_symbols=n, n_eq=len(rows), null_dim=len(basis), forced_equal_groups=len(forced_eq),
               symbols_merged=sum(len(g) for g in forced_eq), forced_zero_d=len(forced_zero))
    res['verdict'] = 'consistent' if not forced_eq and not forced_zero else \
        'contradiction (%d symbols forced into %d shared positions, %d shifts forced to 0)' % (res['symbols_merged'], len(forced_eq), len(forced_zero))
    res['groups'] = forced_eq
    return res

def is_const(vec, n):
    return len(set(vec[:n])) == 1 and all(x == 0 for x in vec[n:])

def planted_ctak(seed=4):
    """Planted control: CTAK over a keyed alphabet; plaintexts made to contain repeats."""
    rng = random.Random(seed)
    sigma = list(range(P)); rng.shuffle(sigma)
    shifts = rng.sample(range(1, P), 26)
    import re
    t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'corpus', 'thricegreatesthe02hermuoft.txt'), encoding='utf-8', errors='ignore').read().lower()
    T = [ord(c) - 97 for c in re.sub(r'[^a-z]', '', t)]
    phrase = T[5000:5030]
    out = {}
    for mi, n in enumerate(NAMES):
        L = len(load()[n]); start = rng.randrange(len(T) - 300)
        p = T[start:start + L]
        a = rng.randrange(20, 50); p[a:a+30] = phrase
        u = rng.randrange(P); c = [rng.randrange(P)]
        for x in p[1:]:
            u = (u + shifts[x]) % P; c.append(sigma[u])
        out[n] = c
    return out

if __name__ == '__main__':
    import alignments as AL
    # planted control
    Mp = planted_ctak()
    saved = dict(AL.M); AL.M.clear(); AL.M.update(Mp)
    lit, iso = AL.build()
    AL.M.clear(); AL.M.update(saved)
    for r in iso:
        short = [p for p in r['pairs'] if p[1] - p[0] <= 20]; r['span'] = [min(p[0] for p in short), max(p[1] for p in short)]
    rp = analyse(iso, Mp)
    print('PLANTED CTAK control: clusters', len(iso), {k: v for k, v in rp.items() if k != 'groups'})
    for i in range(len(iso)):
        r = analyse(iso[:i] + iso[i+1:], Mp)
        if r['verdict'] == 'consistent': print('   planted: consistent after dropping', iso[i]['a'], iso[i]['b'], iso[i]['shift'], iso[i]['span'])

    M = load()
    al = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alignments.json')))
    iso = al['isomorph']
    for r in iso:
        short = [p for p in r['pairs'] if p[1] - p[0] <= 20]; r['span'] = [min(p[0] for p in short), max(p[1] for p in short)]
    lab = ['%s->%s%+d@%d' % (c['a'], c['b'], c['shift'], c['span'][0]) for c in iso]
    full = analyse(iso, M)
    print('EYES, all %d clusters:' % len(iso), {k: v for k, v in full.items() if k != 'groups'})
    out = dict(all=full['verdict'], drop1=[], drop2=[])
    for i in range(len(iso)):
        r = analyse(iso[:i] + iso[i+1:], M)
        out['drop1'].append((lab[i], r['verdict']))
        print('  drop', lab[i], '->', r['verdict'])
    n2 = 0
    for i, j in itertools.combinations(range(len(iso)), 2):
        sub = [c for k, c in enumerate(iso) if k not in (i, j)]
        r = analyse(sub, M)
        if not r['verdict'].startswith('contradiction'):
            n2 += 1; out['drop2'].append((lab[i], lab[j], r['verdict']))
    print('two-cluster deletions that are not contradictions:', n2)
    for x in out['drop2'][:20]: print('  ', x)
    # per-cluster self consistency: each cluster alone
    single = []
    for i, c in enumerate(iso):
        r = analyse([c], M); single.append((lab[i], r['verdict']))
    out['single'] = single
    print('clusters that contradict on their own:', [s for s in single if s[1] != 'consistent'])
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'chain_gf83.json'), 'w'), indent=1)
