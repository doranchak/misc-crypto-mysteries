from pathlib import Path
D = Path(__file__).resolve().parent.parent
import collections, random
rows=[l.split() for l in open(D/'transcription_numbers.txt').read().split('\n') if l.strip()]
G=[[int(x) for x in r] for r in rows]; N=25
seq=[x for r in G for x in r]
def prep(s,p):
    c=collections.Counter((s[i],s[i+p]) for i in range(len(s)-p))
    return sum(v-1 for v in c.values() if v>1)
random.seed(7)
nulls={p:[] for p in range(1,151)}
for _ in range(300):
    s=seq[:]; random.shuffle(s)
    for p in nulls: nulls[p].append(prep(s,p))
import statistics as st
res=[]
for p in range(1,151):
    v=prep(seq,p); m=st.mean(nulls[p]); sd=st.pstdev(nulls[p])
    res.append(((v-m)/sd,p,v,round(m,1)))
for z,p,v,m in sorted(res,reverse=True)[:15]: print(f'period {p:3d}  repeats {v:3d}  null {m}  z={z:.2f}')
print('...lowest'); 
for z,p,v,m in sorted(res)[:5]: print(f'period {p:3d}  repeats {v:3d}  null {m}  z={z:.2f}')
# columns-TB reading period scan
colseq=[G[r][c] for c in range(N) for r in range(N)]
res2=[]
for p in range(1,151):
    v=prep(colseq,p); m=st.mean(nulls[p]); sd=st.pstdev(nulls[p]); res2.append(((v-m)/sd,p,v,round(m,1)))
print('col-reading top'); 
for z,p,v,m in sorted(res2,reverse=True)[:10]: print(f'period {p:3d}  repeats {v:3d}  null {m}  z={z:.2f}')
