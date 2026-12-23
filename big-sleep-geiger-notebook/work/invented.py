"""How were the non-table letters made?  Keyboard top-row share, adjacent-key pairs, reused fragments."""
import sys,os,json; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H)
import numpy as np
from pages import *
rng=np.random.default_rng(7); N=100000
W1="JEVTWQP IXGYLTWIP IPTRS GWYOGWT TRS PSWOX XYW".split(); W2="ROYTR GWYRC YTROCXM Y RQY LLMONXY TLMYES XY TMN GYLETTRTE EVRCH X".split()
pos={c:(y,x+[0,.25,.75][y]) for y,row in enumerate(["QWERTYUIOP","ASDFGHJKL","ZXCVBNM"]) for x,c in enumerate(row)}
adj=np.zeros((26,26),bool)
for a in pos:
    for b in pos: adj[ord(a)-65,ord(b)-65]= a!=b and abs(pos[a][0]-pos[b][0])<=1 and abs(pos[a][1]-pos[b][1])<=1.01
def arr(ws): return np.array([ord(c)-65 for w in ws for c in w]),np.cumsum([len(w) for w in ws])
out={}
for n,ws in (("Sternwood block 1",W1),("Salter message",W2),("both",W1+W2)):
    s,e=arr(ws); ia=np.array([i for i in range(len(s)-1) if i+1 not in e]); o=int(adj[s[ia],s[ia+1]].sum())
    P=rng.permuted(np.tile(s,(N,1)),axis=1); z=adj[P[:,ia],P[:,ia+1]].sum(1)
    top=sum(c in "QWERTYUIOP" for w in ws for c in w); u=(rng.random((N,len(s)))<10/26).sum(1)
    out[n]=dict(letters=len(s),top_row=top,top_share=round(top/len(s),3),p_top_vs_uniform=float((u>=top).mean()),adjacent_key_pairs=o,pairs=len(ia),null=round(z.mean(),1),p_adj=float((z>=o).mean())); print(n,out[n])
def tri(ws): return {w[i:i+3] for w in ws for i in range(len(w)-2)}
sh=tri(W1)&tri(W2); 
def shuf(ws):
    s="".join(ws); s=[s[i] for i in rng.permutation(len(s))]; o=[];k=0
    for w in ws: o.append("".join(s[k:k+len(w)]));k+=len(w)
    return o
z=np.array([len(tri(shuf(W1))&tri(shuf(W2))) for _ in range(20000)])
out["shared trigrams"]=dict(shared=sorted(sh),null=round(z.mean(),2),p=float((z>=len(sh)).mean())); print(out["shared trigrams"])
# small groups RT4 TH5 RS6 TR5 SK4 RQRS against the table
from table_copy import pairs
M=pairs(TABLE,0); ws=["RT","TH","RS","TR","SK","RQRS"]; s,e=arr(ws); ia=np.array([i for i in range(len(s)-1) if i+1 not in e]); o=int(M[s[ia],s[ia+1]].sum())
P=rng.permuted(np.tile(s,(N,1)),axis=1); z=M[P[:,ia],P[:,ia+1]].sum(1); R=rng.integers(0,26,(N,len(s))); z2=M[R[:,ia],R[:,ia+1]].sum(1)
out["small groups vs table"]=dict(hits=o,pairs=len(ia),shuffle_mean=round(z.mean(),2),p_shuffle=float((z>=o).mean()),random_mean=round(z2.mean(),2)); print(out["small groups vs table"])
json.dump(out,open(H+"/../results/invented.json","w"),indent=1)
