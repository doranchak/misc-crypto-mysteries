"""Structural facts about Z408 and its last 18 symbols -> results/stats.json"""
import sys, os, json, math, collections, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from z408lib import *
R = ROWS
out = {'rows': ROWS, 'cipher': C, 'plain': P, 'key': KEY, 'homs': dict(HOMS), 'last': LAST, 'lastp': LASTP}
# cycles (order taken from where each letter's homophones first cycle in part 1)
CYC = {'E': 'ZpW+6NE', 'I': '9PUk', 'T': 'HI5L', 'N': 'O^D(', 'O': 'X!Td', 'R': 'tr\\', 'H': 'M)', 'F': 'JQ', 'D': 'fz'}
last = {}; per_row = collections.defaultdict(lambda: [0, 0]); events = []
for i, s in enumerate(C):
    L = KEY[s]
    if L in CYC and L in last:
        c = CYC[L]; ok = s == c[(c.index(last[L]) + 1) % len(c)]
        per_row[i // 17 + 1][0] += ok; per_row[i // 17 + 1][1] += 1
        events.append((i, L, last[L], s, ok))
    if L in CYC: last[L] = s
out['cycles'] = CYC
out['cycle_per_row'] = {r: per_row[r] for r in sorted(per_row)}
out['cycle_last18'] = [(i + 1, L, a, b, ok) for i, L, a, b, ok in events if i >= 390]
# row x row same-column matches
out['rowmatch'] = [[sum(a == b for a, b in zip(R[i], R[j])) for j in range(24)] for i in range(24)]
# parts and symbol coverage
parts = [C[0:136], C[136:272], C[272:408]]
out['parts_missing'] = [sorted(set(SYMS) - set(p)) for p in parts]
out['part3_body_missing'] = sorted(set(SYMS) - set(C[272:390]))
out['symbol_counts_body'] = dict(collections.Counter(BODY_C))
# letter-frequency test (multinomial log10-likelihoods of the 18 letters)
ENG = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', [8.17,1.49,2.78,4.25,12.70,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.10,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07]))
zs = sum(ENG.values()); ENG = {k: v / zs for k, v in ENG.items()}
hp = {L: len(HOMS.get(L, [])) / 54 for L in ENG}
bc = collections.Counter(KEY[s] for s in BODY_C); bp = {L: bc.get(L, 0) / 390 for L in ENG}
ll = lambda dist: sum(math.log10(max(dist[c], 1e-6)) for c in LASTP)
out['unigram_ll'] = {'English letter frequencies': ll(ENG), 'one symbol per homophone (uniform symbol pick)': ll(hp), 'Z408 body letter frequencies': ll(bp)}
out['letter_counts_last'] = dict(collections.Counter(LASTP))
# distinct symbols / repeats
out['last_pattern'] = [sorted(set(LAST), key=LAST.index).index(s) for s in LAST]
# shared symbols with Z13 / Z32 / Z340
z13 = 'AENz0K0M0[NAM'; z32 = 'C9J|#Ok[AMf8?ORTGX6FDVj%HCELzPW9'
U = sorted(set(C) | set(Z340))
def overlap_p(a, b, trials=20000):
    random.seed(7); obs = len(set(a) & set(b)); k = len(set(b)); hits = 0
    for _ in range(trials):
        if len(set(a) & set(random.sample(U, k))) >= obs: hits += 1
    return obs, hits / trials
out['overlap'] = {'Z32': overlap_p(LAST, z32), 'Z13': overlap_p(LAST, z13)}
json.dump(out, open(os.path.join(HERE, 'results', 'stats.json'), 'w'))
print(out['unigram_ll'], out['overlap'], out['parts_missing'], out['part3_body_missing'])
print(out['cycle_last18'])
