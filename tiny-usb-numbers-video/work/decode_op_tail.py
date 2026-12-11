import re, glob, sys, json
sys.path.insert(0, 'work')
from chain import *
def load(cid):
    t = open(glob.glob('source/comment_%s_*' % cid)[0]).read()
    t = re.sub(r'^\D*(Page|Pages)[^:]*:', '', t)
    return [n for n in map(int, re.findall(r'\d+', t)) if 1 <= n <= 26]
chunks = {c: load(c) for c in ['g6p3foh', 'g6pcjvm', 'g6pcnrg']}
for c, v in chunks.items(): print(c, len(v), v[:8], v[-8:])
allv = chunks['g6p3foh'] + chunks['g6pcjvm'] + chunks['g6pcnrg']
ph, rest, bad, amb = best_b64(letters(allv))
print('concat: phase', ph, 'bad blocks', bad)
L3 = b64_lenient(rest)
print('bad binary groups:', [w for w in L3.split(' ') if w and not set(w) <= set('01')][:10])
L4 = bin_to_chars(L3)
for p2 in range(4):
    L5 = b64_lenient(L4[p2:])
    print(p2, repr(caesar(dec_to_chars(L5), -5))[:400])
