import json, random, collections, math
import numpy as np
D = json.load(open('corrected.json')); s = D['digits']; n=len(s)
a = np.array([int(c) for c in s])
cnt = np.bincount(a, minlength=10)
print('n', n, 'counts', dict(enumerate(cnt.tolist())))
print('IoC', (cnt*(cnt-1)).sum()/(n*(n-1)))
B = np.zeros((10,10), int)
for x,y in zip(a[:-1],a[1:]): B[x,y]+=1
E = np.outer(cnt,cnt)/n
OE = B/E
row = [1,2,3,4,5,6,7,8,9,0]   # number-row order
print('O/E bigram matrix in number-row order (rows=first digit):')
print('    '+' '.join(f'{c:>5}' for c in row))
for r in row:
    print(f'{r:>3} '+' '.join(f'{OE[r,c]:5.2f}' for c in row))
pos_row = {d:i for i,d in enumerate(row)}          # 1..9,0 on number row
pad = {7:(0,0),8:(0,1),9:(0,2),4:(1,0),5:(1,1),6:(1,2),1:(2,0),2:(2,1),3:(2,2),0:(3,0.5)}
def adj_row(x,y): return abs(pos_row[x]-pos_row[y])==1
def adj_num(x,y): return abs(x-y)==1
def adj_pad(x,y):
    (r1,c1),(r2,c2)=pad[x],pad[y]; return x!=y and max(abs(r1-r2),abs(c1-c2))<=1
hand = lambda d: 'L' if d in (1,2,3,4,5) else 'R'
def metrics(a):
    p=list(zip(a[:-1],a[1:])); m=len(p)
    return dict(rowadj=sum(adj_row(x,y) for x,y in p)/m, numadj=sum(adj_num(x,y) for x,y in p)/m,
                padadj=sum(adj_pad(x,y) for x,y in p)/m, double=sum(x==y for x,y in p)/m,
                handalt=sum(hand(x)!=hand(y) for x,y in p)/m)
obs = metrics(a.tolist())
rng = random.Random(1); sh=[]
L=a.tolist()
for _ in range(200):
    rng.shuffle(L); sh.append(metrics(L))
for k in obs:
    v=[d[k] for d in sh]; mu=np.mean(v); sd=np.std(v)
    print(f'{k:8s} obs {obs[k]:.4f}  shuffle {mu:.4f}±{sd:.4f}  z={(obs[k]-mu)/sd:+.1f}')
# specific pairs
def oe(x,y): return (B[x,y]+B[y,x])/(E[x,y]+E[y,x])
print('number-row-only neighbours (not numeric, not pad): 9-0', round(oe(9,0),2))
print('numeric-only neighbours (not on row): 0-1', round(oe(0,1),2))
print('pad-vertical neighbours 1-4 2-5 3-6 4-7 5-8 6-9:', [round(oe(x,x+3),2) for x in range(1,7)])
print('row neighbours 3-4 6-7 (not pad-adjacent):', round(oe(3,4),2), round(oe(6,7),2))
print('doubles O/E:', {d: round(OE[d,d],2) for d in row})
np.save('bigram_counts.npy', B)
