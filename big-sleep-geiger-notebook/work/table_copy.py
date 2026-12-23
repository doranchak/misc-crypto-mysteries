"""Is the Sternwood page copied out of the Salter table?  Score = number of
consecutive letter pairs inside a word that are neighbours along a table row
(left<->right) or column (up<->down), optionally skipping one cell.
Nulls: (a) shuffle the letters of the same text over the same words,
       (b) keep the text, shuffle the letters over the table cells."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, json
from pages import *
rng=np.random.default_rng(1)
def pairs(table,skip):
    rows=[table[r] for r in (2,3,4,5)]; M=np.zeros((26,26),bool)
    def add(a,b):
        a,b=ord(a)-65,ord(b)-65; M[a,b]=M[b,a]=True
    for r in rows:
        for i in range(len(r)):
            for d in range(1,skip+2):
                if i+d<len(r): add(r[i],r[i+d])
    for c in range(13):
        col=[r[c] for r in rows if c<len(r)]
        for i in range(len(col)):
            for d in range(1,skip+2):
                if i+d<len(col): add(col[i],col[i+d])
    return M
def score(words,M):
    return sum(M[ord(a)-65,ord(b)-65] for w in words for a,b in zip(w,w[1:]))
def test(name,words,skip,N=200000):
    M=pairs(TABLE,skip); obs=score(words,M); n=sum(len(w)-1 for w in words)
    s=np.array([ord(c)-65 for c in "".join(words)]); ends=np.cumsum([len(w) for w in words]); 
    ia=np.array([i for i in range(len(s)-1) if i+1 not in ends])
    P=rng.permuted(np.tile(s,(N,1)),axis=1); a=M[P[:,ia],P[:,ia+1]].sum(1)
    cells="".join(TABLE.values()); lens=[13,13,12,12]; b=[]
    for _ in range(20000):
        p="".join(rng.permutation(list(cells))); t={};k=0
        for r,l in zip((2,3,4,5),lens): t[r]=p[k:k+l];k+=l
        b.append(score(words,pairs(t,skip)))
    b=np.array(b)
    r=dict(block=name,skip=skip,pairs=n,hits=int(obs),shuffle_mean=round(a.mean(),2),shuffle_max=int(a.max()),p_shuffle=f"{(np.sum(a>=obs)+1)/(N+1):.1e}",table_mean=round(b.mean(),2),table_max=int(b.max()),p_table=f"{(np.sum(b>=obs)+1)/20001:.1e}")
    print(r,flush=True); return r
B={"Sternwood block 1 (JEVTWQP...)":" ".join(STERNWOOD[0]).split(),
   "Sternwood block 2 (RTFGO...)":" ".join(STERNWOOD[1]).split(),
   "Sternwood block 3 (WFEL...)":" ".join(STERNWOOD[2]).split(),
   "Sternwood last lines (GTOAB...)":["GTOAB","LEXIN","LDXCD","TRUCX"],
   "Salter message (ROYTR...)":["ROYTR","GWYRC","YTROCXM","RQY","LLMONXY","TLMYES","XY","TMN","GYLETTRTE","EVRCH"]}
if __name__=="__main__":
    out=[{a:(b.item() if hasattr(b,"item") else b) for a,b in test(k,v,s).items()} for k,v in B.items() for s in (0,1)]
    json.dump(out,open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"../results/table_copy.json"),"w"),indent=1)
