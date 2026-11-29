import itertools, random
from canon import load
from collections import Counter
gl=load('fit_out4.json')
F=['UL','UR','cu','LL','LR','cl']; RAD=[4,4,2,4,4,2]
G=sorted(set(tuple(c[f] for f in F) for r,c,g in gl))
def count_para(S, op):
    # count pairs (a,b),(c,d) distinct unordered with op(a,b)==op(c,d) i.e. sums equal: a+b = c+d
    cnt=Counter()
    for a,b in itertools.combinations_with_replacement(range(len(S)),2):
        cnt[op(S[a],S[b])]+=1
    return sum(v*(v-1)//2 for v in cnt.values())
add4=lambda x,y: tuple((u+v)%m for u,v,m in zip(x,y,RAD))
xor=lambda x,y: tuple(u^v for u,v in zip(x,y))
print('real Z4 add:',count_para(G,add4),' xor:',count_para(G,xor))
# random baseline: random subsets of same size from full space, maintaining per-field marginals by shuffling columns
rs=[];rx=[]
for _ in range(200):
    cols=[ [g[i] for g in G] for i in range(6)]
    for c in cols: random.shuffle(c)
    S=list(zip(*cols))
    rs.append(count_para(S,add4)); rx.append(count_para(S,xor))
import statistics as st
print('shuffled Z4 add mean',st.mean(rs),'sd',st.pstdev(rs),' xor mean',st.mean(rx),'sd',st.pstdev(rx))
