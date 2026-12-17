import os, collections, itertools
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(root,'results','ciphertext.txt')).read().strip()
runs = [(k,''.join(g)) for k,g in itertools.groupby(s, key=lambda c: 'D' if c.isdigit() else 'N')]
D = [r for k,r in runs if k=='D']
print('runs without 1:', [r for r in D if '1' not in r])
print('position of 1 (index, len):', collections.Counter((r.index('1'), len(r)) for r in D if '1' in r))
print('1 at start', sum(r[0]=='1' for r in D), '1 at end', sum(r[-1]=='1' for r in D))
sets = collections.Counter(''.join(sorted(r)) for r in D)
print('repeated digit sets:', [(k,v) for k,v in sets.items() if v>1])
# pair co-occurrence across runs
co = collections.Counter()
for r in D:
    for a,b in itertools.combinations(sorted(r),2): co[a+b]+=1
print('co-occurring pairs top', co.most_common(12))
# expected under uniform sampling without replacement with the same lengths
import random
random.seed(1)
sims=[]
for t in range(20000):
    cnt=sum('1' in random.sample('0123456789',len(r)) for r in D)
    sims.append(cnt)
print('uniform-sample: runs containing 1: mean %.1f max %d (observed %d)'%(sum(sims)/len(sims), max(sims), sum('1' in r for r in D)))
