"""Derive the alignment set used by the crib propagator.
Literal: runs of >=3 consecutive positions where two messages carry the same trigram
         at the same index (shared sections) -> same plaintext there.
Isomorph: for messages A,B and shift s, repeat pairs (i,j) with A[i]==A[j] and
         B[i+s]==B[j+s] (gap <= 40). Pairs are merged into clusters when their spans
         overlap or sit within 8 positions; clusters with >=3 pairs, two of them short (gap <= 8) and within 20 positions
         of each other, are kept and read as
         "plaintext A[k] == plaintext B[k+s] for k in the cluster span" (inclusive model).
"""
import sys, json, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from noita import load, NAMES
M = load()

def literal_runs(a, b, minlen=3):
    A, B = M[a], M[b]; out = []; k = 0
    n = min(len(A), len(B))
    while k < n:
        if A[k] == B[k]:
            j = k
            while j < n and A[j] == B[j]: j += 1
            if j - k >= minlen: out.append((k, j - 1))
            k = j
        else: k += 1
    return out

def iso_clusters(a, b, maxgap=40, minpairs=3, join=8, smax=70):
    A, B = M[a], M[b]; res = []
    for s in range(-smax, smax + 1):
        if a == b and s <= 0: continue
        pairs = []
        for i in range(len(A)):
            for j in range(i + 1, min(len(A), i + maxgap + 1)):
                if A[i] == A[j] and 0 <= i + s and j + s < len(B) and B[i + s] == B[j + s]:
                    if a != b and s == 0 and A[i] == B[i]: continue   # literal, handled above
                    pairs.append((i, j))
        pairs.sort()
        cl = []
        for p in pairs:
            if cl and p[0] <= cl[-1]['end'] + join:
                cl[-1]['end'] = max(cl[-1]['end'], p[1]); cl[-1]['pairs'].append(p)
            else:
                cl.append({'start': p[0], 'end': p[1], 'pairs': [p]})
        for c in cl:
            short = [q for q in c['pairs'] if q[1] - q[0] <= 8]
            dense = any(abs(u[0] - v[0]) <= 20 for k, u in enumerate(short) for v in short[k+1:])
            if len(c['pairs']) >= minpairs and dense:
                res.append(dict(a=a, b=b, shift=s, start=c['start'], end=c['end'], pairs=c['pairs']))
    return res

def build():
    lit, iso = [], []
    for x in range(len(NAMES)):
        for y in range(x, len(NAMES)):
            a, b = NAMES[x], NAMES[y]
            if a != b:
                for s, e in literal_runs(a, b):
                    lit.append(dict(a=a, b=b, shift=0, start=s, end=e))
            iso += iso_clusters(a, b)
    return lit, iso

if __name__ == '__main__':
    lit, iso = build()
    print('literal runs:', len(lit))
    for r in lit: print('  %s~%s %d..%d' % (r['a'], r['b'], r['start'], r['end']))
    print('isomorph clusters:', len(iso))
    for r in iso: print('  %s->%s shift %+d  %d..%d  pairs %s' % (r['a'], r['b'], r['shift'], r['start'], r['end'], r['pairs']))
    json.dump({'literal': lit, 'isomorph': iso}, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'alignments.json'), 'w'), indent=1)
