# Find homophone groups as sets of symbols whose merged occurrence sequence is a repeated cycle
import os, sys, itertools, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkstreams import V, diag, stream
def periodic_ok(seq, k):
    # seq is the merged symbol sequence; perfect cycle: seq[i] == seq[i+k] and first k distinct
    if len(set(seq[:k])) != k: return False
    return all(seq[i] == seq[i + k] for i in range(len(seq) - k))
def merged(pos, S):
    return [x for _, x in sorted((i, a) for a in S for i in pos[a])]
def bron(R, P, X, G, out):
    if not P and not X: out.append(R); return
    for v in list(P):
        bron(R | {v}, P & G[v], X & G[v], G, out); P = P - {v}; X = X | {v}
def analyse(s, minocc=4):
    pos = collections.defaultdict(list)
    for i, ch in enumerate(s): pos[ch].append(i)
    syms = sorted(pos)
    G = {a: set() for a in syms}
    for a, b in itertools.combinations(syms, 2):
        if periodic_ok(merged(pos, (a, b)), 2): G[a].add(b); G[b].add(a)
    cl = []; bron(set(), set(syms), set(), G, cl)
    good = []
    for c in cl:
        if len(c) < 2: continue
        # all subsets of size>=2 that are perfectly periodic, keep maximal
        for k in range(len(c), 1, -1):
            for sub in itertools.combinations(sorted(c), k):
                seq = merged(pos, sub)
                if periodic_ok(seq, k): good.append((len(seq), ''.join(seq[:k]), sub))
    good = sorted(set(good), key=lambda x: (-x[0], x[1]))
    return pos, good
if __name__ == '__main__':
    which = sys.argv[1]
    s = stream(V[which])
    pos, good = analyse(s)
    used = set(); chosen = []
    for n, cyc, sub in good:   # greedy: largest total occurrences first
        if used & set(sub): continue
        chosen.append((n, cyc)); used |= set(sub)
    print(which, 'greedy groups (total occ, cycle order):')
    for n, cyc in chosen: print('  %3d  %s' % (n, cyc))
    print('  singletons:', ''.join(sorted(set(pos) - used)), [len(pos[x]) for x in sorted(set(pos) - used)])
