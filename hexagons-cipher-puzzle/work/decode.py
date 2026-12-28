# Hexagons (r/codes 1ihntva, u/anon00f) -- decoder.
# Concentric hexagonal rings around the image-centre cell, each ring read clockwise starting
# at the cell k steps due WEST of the centre; colour runs counted continuously ring after ring.
# Each run length is one letter (simple substitution, key below).
import json, itertools
from collections import Counter
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
# doubled-column offset coords (r, h): neighbours E(0,+2) NE(-1,+1) NW(-1,-1) W(0,-2) SW(+1,-1) SE(+1,+1)
E,NE,NW,W,SW,SE=(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)
CENTER=(10,18)            # image centre (501.5, 499.5) px
def ring(k):
    if k==0: return [CENTER]
    r,h=CENTER[0]+W[0]*k, CENTER[1]+W[1]*k          # start k cells west of centre
    out=[]
    for d in (NE,E,SE,SW,W,NW):                        # clockwise on screen
        for _ in range(k):
            out.append((r,h)); r+=d[0]; h+=d[1]
    assert (r,h)==(CENTER[0]+W[0]*k, CENTER[1]+W[1]*k)
    return out
path=[c for k in range(0,10) for c in ring(k)]
runs=[(c,len(list(g))) for c,g in itertools.groupby(col[x] for x in path)]
vals=[n for _,n in runs]
KEY={1:'E',2:'S',3:'O',4:'R',5:'T',6:'N',7:'A',8:'D',9:'L',10:'M',11:'F',12:'H',13:'X',14:'G',15:'U',16:'I'}
pt=''.join(KEY.get(v,'?') for v in vals)
if __name__=='__main__':
    print('cells on path',len(path),'runs',len(runs),'sum',sum(vals))
    print(' '.join(f'{c}{n}' for c,n in runs))
    print(pt)
    # consistency: one value -> one letter given the crib-derived plaintext
    PLAIN='ENDLESSSTREAMSOFHEXAGONSANDOTHERFUNMATERIALS'
    m={}
    ok=all(m.setdefault(v,p)==p for v,p in zip(vals,PLAIN)) and len(set(m.values()))==len(m)
    print('consistent bijection with', PLAIN, ok, len(PLAIN))
    print('letter freq', Counter(PLAIN).most_common())
    # where does the run after ring 9 go (filler)
    r10=ring(10)
    print('ring10 first cells', ''.join(col.get(c,'?') for c in r10[:8]), 'last ring9 colour', col[path[-1]])
    json.dump({'path':path,'runs':runs,'values':vals,'plaintext':pt,'key':KEY},open('results/decode.json','w'))
