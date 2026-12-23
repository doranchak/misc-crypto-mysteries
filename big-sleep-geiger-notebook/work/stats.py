"""Letter statistics of every block, and the alphabetical drift in the table's columns."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from collections import Counter
import numpy as np, json
from pages import *
rng=np.random.default_rng(2)
def ic(s):
    n=len(s); return sum(v*(v-1) for v in Counter(s).values())/(n*(n-1))
if __name__=="__main__":
    T="".join(TABLE.values()); S="".join(letters(x) for x in SALTER_TEXT); W="".join(block(i) for i in range(7))
    sets={"Salter message":S,"Salter table":T,"Sternwood whole page":W,"Sternwood block 1":block(0),"Sternwood blocks 2-3":block(1)+block(2),"Salter message + Sternwood block 1":S+block(0)}
    out={}
    for k,s in sets.items():
        v=sum(c in "AEIOU" for c in s)/len(s); c=Counter(s)
        r=rng.integers(0,26,(100000,len(s))); cnt=np.stack([(r==i).sum(1) for i in range(26)]); icr=(cnt*(cnt-1)).sum(0)/(len(s)*(len(s)-1))
        out[k]=dict(n=len(s),distinct=len(c),IC=round(ic(s),4),p_IC_le_random=round(float((icr<=ic(s)).mean()),4),p_IC_ge_random=round(float((icr>=ic(s)).mean()),4),vowels=round(v,3),missing="".join(x for x in "ABCDEFGHIJKLMNOPQRSTUVWXYZ" if x not in c),top=c.most_common(8))
        print(k,out[k])
    # column drift
    rows=[TABLE[r] for r in (2,3,4,5)]
    def drift(rows):
        up=nxt=0
        for c in range(13):
            col=[ord(r[c]) for r in rows if c<len(r)]
            for a,b in zip(col,col[1:]): up+=b>a; nxt+=b-a==1
        return up,nxt
    u,n=drift(rows); U=[];N=[]
    for _ in range(50000):
        a,b=drift(["".join(rng.permutation(list(r))) for r in rows]); U.append(a);N.append(b)
    U=np.array(U);N=np.array(N)
    out["column drift"]=dict(steps=37,ascending=u,asc_null=round(float(U.mean()),1),p_asc=float((U>=u).mean()),next_letter=n,next_null=round(float(N.mean()),2),next_max=int(N.max()),p_next=float((N>=n).mean()))
    print(out["column drift"])
    json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../results/stats.json"),"w"),indent=1)
