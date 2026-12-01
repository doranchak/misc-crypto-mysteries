import sys
sys.path.insert(0, '.')
from solved import *
from kv import keyed, score
from collections import Counter
EN=[8.2,1.5,2.8,4.3,12.7,2.2,2.0,6.1,7.0,0.15,0.77,4.0,2.4,6.7,7.5,1.9,0.095,6.0,6.3,9.1,2.8,0.98,2.4,0.15,2.0,0.074]
def solve_cols(c, per, P, C):
    cols=[c[i::per] for i in range(per)]
    sh=[]
    for col in cols:
        best=None
        for s in range(26):
            cnt=[0]*26
            for ch in col: cnt[A.index(P[(C.index(ch)-s)%26])]+=1
            n=len(col)
            chi=sum((cnt[j]-n*EN[j]/100)**2/(n*EN[j]/100) for j in range(26))
            if best is None or chi<best[0]: best=(chi,s)
        sh.append(best[1])
    p=''.join(P[(C.index(ch)-sh[i%per])%26] for i,ch in enumerate(c))
    return score(p), sh, p
if __name__=='__main__':
    c=CHUNKS[int(sys.argv[1])]; per=int(sys.argv[2])
    words=sys.argv[3].split(',')
    res=[]
    for w1 in words:
        for w2 in words:
            P=keyed(w1) if w1!='-' else A; C=keyed(w2) if w2!='-' else A
            for PP in (P,P[::-1]):
                s,sh,p=solve_cols(c,per,PP,C)
                res.append((s,w1,w2,PP==P,sh,p[:80]))
    res.sort(reverse=True)
    for r in res[:10]: print(r)
