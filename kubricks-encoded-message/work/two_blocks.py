"""Hypothesis: groups 1-8 = columns of a 5x8 block, groups 9-16 (first 3 letters) = columns of a 3x8 block.
Exhaustive over all 8! column orders; score rows read left->right, top->bottom."""
import sys, itertools, numpy as np
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/kubricks-encoded-message/work')
import ng
G=ng.CT_GROUPS.split()
A=G[:8]; B=[g[:3] for g in G[8:]]; B5=G[8:]
def rows(cols,perm,h):
    return ''.join(cols[perm[c]][r] for r in range(h) for c in range(8))
res=[]
for name,cols,h in (('A',A,5),('B3',B,3),('B5',B5,5)):
    best=[]
    for perm in itertools.permutations(range(8)):
        t=rows(cols,perm,h); s=ng.score(t)/(len(t)-3)
        best.append((s,perm,t))
    best.sort(reverse=True)
    print(name,[(round(s,3),p) for s,p,t in best[:5]])
    with open('../results/two_blocks_'+name+'.txt','w') as f:
        for s,p,t in best[:200]: f.write(f'{s:.3f}\t{p}\t{t}\n')
# joint: same perm both blocks, 8 rows (A then B3)
best=[]
for perm in itertools.permutations(range(8)):
    t=rows(A,perm,5)+rows(B,perm,3); s=ng.score(t)/(len(t)-3); best.append((s,perm,t))
best.sort(reverse=True); print('joint',[(round(s,3),p) for s,p,t in best[:5]])
with open('../results/two_blocks_joint.txt','w') as f:
    for s,p,t in best[:200]: f.write(f'{s:.3f}\t{p}\t{t}\n')
