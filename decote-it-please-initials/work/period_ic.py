import sys; sys.path.insert(0,'.')
from common import *
from collections import Counter
def ic(s):
    c=Counter(s);n=len(s)
    return sum(v*(v-1) for v in c.values())/(n*(n-1)) if n>1 else 0
parts=load_parts(); P=[''.join(w[0] for w in p).upper() for p in parts]
for i,ct in enumerate(P+[''.join(P)]):
    print('part',i+1,len(ct))
    for per in range(1,16):
        cols=[ct[j::per] for j in range(per)]
        print('  per',per,'avgIC=%.4f'%(sum(ic(c) for c in cols)/per))
