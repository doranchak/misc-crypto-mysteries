import re,numpy as np,sys
# Word-by-word DP alignment that finds the cycle slips. Run from a folder holding
# lm5.bin (from buildlm.py), ct.txt (= data/transcription.txt) and kb.py.
sys.path.insert(0,'.')
from kb import R,L
LM=np.fromfile('lm5.bin',dtype=np.float32).reshape((27,)*5)
t=open('ct.txt').read().strip()
# provisional c->p maps: col0=U col1=R col2=D col3=L  (from SA), R/L exact
cols=["GYRUDCVQKNMOIJLPAFZXBTSEHW","LVXSWDGKUHQJNBIOFEARYCPZTM","QGDEFRTYMUIOXHLPBCWVNKZSJA","SNGFRVHWOKLAQMPZJTDYIBECUX"]
cols[1]=''.join(L(chr(65+i)) for i in range(26))   # R inverse = L
cols[3]=''.join(R(chr(65+i)) for i in range(26))
if len(sys.argv)>1: cols=open(sys.argv[1]).read().split()
def dec(w,off): return ''.join(cols[(off+i)%4][ord(ch)-65] for i,ch in enumerate(w))
def wscore(s):
    a=[26]*4+[ord(x)-65 for x in s]+[26]
    return float(sum(LM[a[i-4],a[i-3],a[i-2],a[i-1],a[i]] for i in range(4,len(a))))
SLIP=float(sys.argv[2]) if len(sys.argv)>2 else 12.0
result=[]
for si,s in enumerate(t.split('_')):
    toks=re.findall(r"[A-Z]+|[^A-Z]",s)
    words=[g for g in toks if g.isalpha()]
    # DP
    INF=-1e9; n=len(words)
    best=[[INF]*4 for _ in range(n+1)]; back=[[None]*4 for _ in range(n+1)]
    best[0][0]=0
    for j in range(n):
        for o in range(4):
            if best[j][o]==INF: continue
            for o2 in range(4):
                pen=0 if o2==o else -SLIP
                sc=best[j][o]+pen+wscore(dec(words[j],o2))
                nxt=(o2+len(words[j]))%4
                if sc>best[j+1][nxt]: best[j+1][nxt]=sc; back[j+1][nxt]=(o,o2)
    o=int(np.argmax(best[n])); offs=[None]*n
    for j in range(n,0,-1):
        po,o2=back[j][o]; offs[j-1]=o2; o=po
    # report
    pos=0; out=[]
    for j,w in enumerate(words):
        exp=pos%4
        d=dec(w,offs[j]); out.append(d if offs[j]==exp else f"<{(offs[j]-exp)%4}>{d}")
        result.append((si,j,w,offs[j],pos))
        pos+=len(w)
    print(si,' '.join(out))
import json; json.dump(result,open('align.json','w'))
