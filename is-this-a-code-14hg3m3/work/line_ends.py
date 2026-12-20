# Line-final glyph test: how often does a line end in the thin vertical stroke ㅣ, vs. its overall rate?
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
L = load(); HERE = os.path.dirname(os.path.abspath(__file__))
allg = [g for k in L for g in L[k]]
p = allg.count('ㅣ') / len(allg)
fin = sum(1 for k in L if L[k][-1] == 'ㅣ'); n = len(L)
pv = sum(math.comb(n, j) * p ** j * (1 - p) ** (n - j) for j in range(fin, n + 1))
print(f"ㅣ overall rate {p:.3f}; lines ending in ㅣ: {fin}/{n} (expected {n*p:.1f}); binomial P(>= {fin}) = {pv:.2e}")
# also lines ending in a vertical-stroke vowel of any kind
V = set('ㅣㅏㅓㅑㅕㅐㅒㅔ')
q = sum(1 for g in allg if g in V) / len(allg); fv = sum(1 for k in L if L[k][-1] in V)
pv2 = sum(math.comb(n, j) * q ** j * (1 - q) ** (n - j) for j in range(fv, n + 1))
print(f"vertical-stroke glyph rate {q:.3f}; lines ending in one: {fv}/{n}; P = {pv2:.2e}")
U = json.load(open(os.path.join(HERE, '..', 'results', 'units_auto.json')))['units']
ends = [max(u['x1'] for u in U if u['line'] == k - 1) for k in sorted(L)]
print('right edge of last glyph per line (px):', ends)
