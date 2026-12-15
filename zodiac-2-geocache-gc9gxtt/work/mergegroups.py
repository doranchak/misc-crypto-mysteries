# Merge cycle-detected homophone groups into single symbols and write azsolve input
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mkstreams import V, diag, stream
from cyclegroups import analyse
which, out = sys.argv[1], sys.argv[2]
s = stream(V[which])
pos, good = analyse(s)
used = set(); rep = {}
for n, cyc, sub in good:
    if used & set(sub): continue
    used |= set(sub)
    for x in sub: rep[x] = cyc[0]
m = ''.join(rep.get(ch, ch) for ch in s)
print(len(set(m)), 'symbols after merge')
open(out, 'w').write(' '.join(str(ord(ch)) for ch in m) + '\n')
