"""Statistics of Part II used in the report -> ../results/stats.json"""
import json, random, re, statistics
from collections import Counter
from math import lgamma
src = open('../src/ciphertext.txt').read(); C = src.split('II.')[1].strip(); n = len(C)
def ic(s):
    f = Counter(s); m = len(s); return sum(v * (v - 1) for v in f.values()) / (m * (m - 1)) * 26
def pic(s, p):
    t = w = 0
    for r in range(p):
        col = s[r::p]; f = Counter(col); m = len(col); t += sum(v * (v - 1) for v in f.values()); w += m * (m - 1)
    return t / w * 26
def segll(cnt, m, a=0.5): return lgamma(26 * a) - lgamma(26 * a + m) + sum(lgamma(a + x) - lgamma(a) for x in cnt)
def bestsplit(s):
    best = None; tot = Counter(s); whole = segll([tot[ch] for ch in tot], len(s))
    for k in range(20, len(s) - 20):
        a = Counter(s[:k]); b = Counter(s[k:])
        v = segll(list(a.values()), k) + segll(list(b.values()), len(s) - k) - whole
        if best is None or v > best[0]: best = (v, k)
    return best
out = {'length': n, 'ic': ic(C), 'freq': Counter(C).most_common(),
       'periodic_ic': {p: round(pic(C, p), 3) for p in range(1, 31)}}
random.seed(0)
out['ic_uniform_random_mean'] = statistics.mean(ic(''.join(random.choice('ABCDEFGHIJKLMNOPQRSTUVWXYZ') for _ in range(n))) for _ in range(300))
r = bestsplit(C); nulls = []
for t in range(200):
    l = list(C); random.seed(t); random.shuffle(l); nulls.append(bestsplit(''.join(l))[0])
out['change_point'] = {'position': r[1], 'llr': r[0], 'null_max_200_shuffles': max(nulls), 'null_mean': statistics.mean(nulls)}
out['ic_first_159'] = ic(C[:159]); out['ic_rest'] = ic(C[159:])
pos = set(range(17, n, 18)); filler = ''.join(C[i] for i in range(n) if i not in pos)
out['filler'] = {'length': len(filler), 'ic': ic(filler), 'ic_first_half': ic(filler[:len(filler)//2]), 'ic_second_half': ic(filler[len(filler)//2:])}
chart = {}
for L in sorted(set(C)):
    bins = [0] * 41
    for i, ch in enumerate(C):
        if ch == L: bins[i // 10] += 1
    chart[L] = bins
out['letter_by_10_position_bins'] = chart
json.dump(out, open('../results/stats.json', 'w'), indent=1)
print({k: (round(v, 3) if isinstance(v, float) else v) for k, v in out.items() if k in ('length', 'ic', 'ic_first_159', 'ic_rest', 'change_point', 'filler', 'ic_uniform_random_mean')})
