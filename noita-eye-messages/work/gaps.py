import sys, random, collections
sys.path.insert(0, '.')
from noita import load, NAMES, ascii32
M = load()
DMAX = 20
def pairs(seqs):
    raw = collections.Counter(); seen = set(); dedup = collections.Counter(); lst = collections.defaultdict(list)
    for n in NAMES:
        s = seqs[n]
        for i in range(len(s)):
            for d in range(1, DMAX+1):
                j = i + d
                if j < len(s) and s[i] == s[j]:
                    raw[d] += 1
                    key = tuple(s[i:j+1])
                    if key not in seen:
                        seen.add(key); dedup[d] += 1; lst[d].append((n, i, ascii32(s[i:j+1])))
    return raw, dedup, lst
if __name__ == '__main__':
    raw, dedup, lst = pairs(M)
    L = [len(M[n]) for n in NAMES]
    exp = {d: sum(max(0, l-d) for l in L)/83 for d in range(1, DMAX+1)}
    print('d   raw  dedup  expected(random,83)')
    for d in range(1, DMAX+1):
        print('%2d %4d %5d %8.1f' % (d, raw[d], dedup[d], exp[d]))
    print('distance-4 repeats (dedup):')
    for x in lst[4]: print('  ', x)
    print('distance-2 repeats (dedup):')
    for x in lst[2]: print('  ', x)
