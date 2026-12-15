# Longest stretches without a repeated symbol (row-major reading); compare to shuffles
import os, random
H = os.path.dirname(os.path.abspath(__file__))
rd = lambda p: ''.join(open(p).read().split())
V = {'v1': rd(os.path.join(H, '../results/old_ascii_from_page_2023.txt')),
     'v2': rd(os.path.join(H, '../results/current_ascii_from_page.txt')),
     'Z340': rd(os.path.join(H, 'data/z340.txt'))}
def runs(s):
    best = []
    for i in range(len(s)):
        seen = set(); j = i
        while j < len(s) and s[j] not in seen: seen.add(s[j]); j += 1
        best.append(j - i)
    return best
for k, c in V.items():
    r = runs(c)
    m = max(r)
    null = []
    for t in range(300):
        l = list(c); random.shuffle(l); null.append(max(runs(''.join(l))))
    null.sort()
    print(k, 'max distinct run', m, 'at', [i for i, x in enumerate(r) if x == m], 'null median', null[150], '99%', null[297])
    # per row-block: how many distinct symbols in each pair of rows
    print('   distinct per row:', [len(set(c[i:i+17])) for i in range(0, 340, 17)])
    print('   distinct per 2 rows:', [len(set(c[i:i+34])) for i in range(0, 340, 34)])
