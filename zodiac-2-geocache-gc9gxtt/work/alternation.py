# Homophone-cycle detection: pairs of symbols whose occurrences strictly alternate in the stream
import os, sys, itertools, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkstreams import V, diag, stream
def alt_pairs(s, minocc=6):
    pos = collections.defaultdict(list)
    for i, ch in enumerate(s): pos[ch].append(i)
    out = []
    for a, b in itertools.combinations(sorted(pos), 2):
        m = sorted([(i, a) for i in pos[a]] + [(i, b) for i in pos[b]])
        seq = [x for _, x in m]
        if len(seq) < minocc: continue
        bad = sum(seq[i] == seq[i + 1] for i in range(len(seq) - 1))
        if bad == 0: out.append((a, b, len(seq)))
    return out
def groups(s, minocc=6):
    pr = alt_pairs(s, minocc)
    g = collections.defaultdict(set)
    for a, b, n in pr: g[a].add(b); g[b].add(a)
    return pr, g
if __name__ == '__main__':
    for k, c in V.items():
        for lab, s in (('z340', stream(c)), ('raw', c)):
            pr, g = groups(s)
            print(k, lab, 'alternating pairs:', len(pr))
            if lab == 'z340':
                # connected components
                seen = set(); comps = []
                for x in sorted(g):
                    if x in seen: continue
                    st = [x]; comp = set()
                    while st:
                        y = st.pop()
                        if y in comp: continue
                        comp.add(y); st.extend(g[y])
                    seen |= comp; comps.append(''.join(sorted(comp)))
                print('   components:', comps)
