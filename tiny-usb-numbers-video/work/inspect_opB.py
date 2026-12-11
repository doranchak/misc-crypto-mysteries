import re, glob, sys
sys.path.insert(0, 'work')
from chain import *
def load(cid):
    t = open(glob.glob('source/comment_%s_*' % cid)[0]).read()
    t = re.sub(r'^\D*(Page|Pages)[^:]*:', '', t)
    return [n for n in map(int, re.findall(r'\d+', t)) if 1 <= n <= 26]
op = load('g6p3foh') + load('g6pcjvm') + load('g6pcnrg')
ph, rest, bad, amb = best_b64(letters(op))
L3 = b64_lenient(rest)
print(repr(L3[:300]))
L4 = bin_to_chars(L3)
print(repr(L4[:200]))
L5 = b64_lenient(L4[2:])
print(repr(L5[:200]))
