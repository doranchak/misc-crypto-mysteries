"""Structural statistics for the r/codes 1ywtlz5 'Classical Cipher' (u/TTFH3500).
Run from this folder:  python3 analysis.py   -> ../results/analysis.json
Needs only the standard library (the English corpus null uses ../results/english_sample.txt if present)."""
import json, random, os
from collections import Counter, defaultdict
HERE=os.path.dirname(os.path.abspath(__file__))
s=open(os.path.join(HERE,'ct.txt')).read().strip()
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
t=s.replace('?','')
qpos=[i for i,c in enumerate(s) if c=='?']
def ic(x):
    n=len(x); return sum(v*(v-1) for v in Counter(x).values())/(n*(n-1))*26 if n>1 else 0
def colic(x,p): return sum(ic(x[j::p]) for j in range(p))/p
out={'ciphertext':s,'letters':t,'length_with_q':len(s),'length_letters':len(t),'q_positions':qpos,
     'segments':[len(x) for x in s.split('?')],'ic_letters':round(ic(t),4),
     'freq':dict(sorted(Counter(t).items()))}
out['periodic_ic_letters']={p:round(colic(t,p),3) for p in range(1,31)}
out['periodic_ic_with_q']={p:round(colic(s,p),3) for p in range(1,31)}
# repeats
reps=[]
L=3; seen=defaultdict(list)
for i in range(len(s)-L+1): seen[s[i:i+L]].append(i)
for k,v in seen.items():
    if len(v)>1:
        for a in range(len(v)):
            for b in range(a+1,len(v)):
                i,j=v[a],v[b]; nq=sum(1 for q in qpos if i<q<j)
                reps.append({'gram':k,'s':[i,j],'s_dist':j-i,'t_dist':j-i-nq,'q_between':nq})
out['trigram_repeats']=sorted(reps,key=lambda r:r['s'][0])
# odd/even streams & pairs
odd=t[1::2]; even=t[0::2]
out['odd_stream_periodic_ic']={p:round(colic(odd,p),3) for p in range(1,21)}
out['even_stream_periodic_ic']={p:round(colic(even,p),3) for p in range(1,21)}
def blockIC(x,b,off,P):
    blocks=[x[i:i+b] for i in range(off,len(x)-b+1,b)]
    co=pr=0
    for j in range(P):
        c=Counter(blocks[j::P]); m=len(blocks[j::P]); co+=sum(v*(v-1) for v in c.values()); pr+=m*(m-1)
    return co/pr*(26**b) if pr else 0
out['digraph_ic']={f'offset{off}':{P:round(blockIC(t,2,off,P),2) for P in (1,2,3,4,6)} for off in (0,1)}
pairs=[t[i:i+2] for i in range(1,len(t)-1,2)]
out['pairs']=pairs
out['pair_first_letter_column_ic']=[round(ic(odd[j::3]),3) for j in range(3)]
out['pair_second_letter_column_ic']=[round(ic(even[1:][j::3]),3) for j in range(3)]
json.dump(out,open(os.path.join(HERE,'..','results','analysis.json'),'w'),indent=1)
print('wrote analysis.json; IC',out['ic_letters'],'digraph IC off1 P3',out['digraph_ic']['offset1'][3])
