# try many digit->bit maps (parity, <=k thresholds, specific sets) and widths; print scores only
import itertools
L=['226263372263212212102231235211272262633922213262472231','221111222119223123521128226263302231221232482262213211','272262123211292262132221102231223122211722621111221219']
S=''.join(L)
def dec(b,w):
    out=''
    for i in range(0,len(b)-w+1,w):
        v=int(b[i:i+w],2)
        if w<=6: out+=chr(64+v) if 1<=v<=26 else ('_' if v==0 else '.')
        else: out+=chr(v) if 32<=v<127 else '.'
    return out
import math
from collections import Counter
eng='ETAOINSHRDLCUMWFGYPBVKJXQZ'
def sc(t,w):
    if w<=6:
        good=sum(c.isalpha() for c in t)/len(t)
        # english letter freq correlation crude
        C=Counter(c for c in t if c.isalpha())
        top=sum(C[c] for c in 'ETAOINSHR')/max(1,sum(C.values()))
        return good*top
    else:
        return sum(c.isalpha() or c==' ' for c in t)/len(t)
res=[]
digits='0123456789'
# all subsets of digits mapped to 1 (others 0): 1024 maps
for mask in range(1,1023):
    ones=set(d for i,d in enumerate(digits) if mask>>i&1)
    for drop in ('',):
        for mode in ('concat','perline'):
            srcs=[S] if mode=='concat' else L
            for w in (5,6,7,8):
                for off in range(w):
                    t=''.join(dec(''.join('1' if c in ones else '0' for c in s)[off:],w) for s in srcs)
                    res.append((sc(t,w),''.join(sorted(ones)),mode,w,off))
res.sort(reverse=True)
for r in res[:15]: print(r)
