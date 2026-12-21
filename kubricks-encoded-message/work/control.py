"""Exhaustive test of all 8! column orders on each block separately, plus a shuffled-letters control.
Needs colossus english_quadgrams.txt (path in ng.py)."""
import sys, itertools, numpy as np
P='/Users/doranchak/projects/github/misc-crypto-mysteries/kubricks-encoded-message/'
sys.path.insert(0,P+'work'); import ng
T,floor=ng.table()
perms=np.array(list(itertools.permutations(range(8))),dtype=np.int64)
def scores(block,h):           # block: 8 groups; h rows used
    M=np.array([[ (ord(ch)-65 if ch.isalpha() else 26) for ch in g[:h]] for g in block]).T  # h x 8
    X=M[:,perms].transpose(1,0,2).reshape(len(perms),-1)
    i=((X[:,:-3]*27+X[:,1:-2])*27+X[:,2:-1])*27+X[:,3:]
    return T[i].mean(axis=1)
G=ng.CT_GROUPS.split(); G2=G[:]; G2[15]='HNYXX'
true=(3,1,5,2,7,4,0,6); ti=[tuple(p) for p in perms].index(true)
for name,g in (('message copy',G),('collation copy',G2)):
    for bn,b,h in (('block 1, 5 rows',g[:8],5),('block 2, first 3 rows',g[8:],3),('block 2, all 5 rows',g[8:],5)):
        s=scores(b,h); o=np.argsort(-s); 
        print(f'{name:15s}{bn:24s} best {s[o[0]]:.3f} order {tuple(int(v)+1 for v in perms[o[0]])}  rank of THOMAS order {int((s>s[ti]).sum())+1}  mean {s.mean():.3f} sd {s.std():.3f}  z={(s[o[0]]-s.mean())/s.std():.1f}')
rng=np.random.default_rng(1); best=[]; agree=0; N=400
L1=''.join(G2[:8]); L2=''.join(x[:3] for x in G2[8:])
for t in range(N):
    a=''.join(rng.permutation(list(L1))); b=''.join(rng.permutation(list(L2)))
    A=[a[i:i+5] for i in range(0,40,5)]; B=[b[i:i+3] for i in range(0,24,3)]
    sa=scores(A,5); sb=scores(B,3); best.append(sa.max()); agree+= sa.argmax()==sb.argmax()
print(f'control: {N} random shuffles of the same letters: best block-1 score mean {np.mean(best):.3f}, max {np.max(best):.3f}; both blocks choosing the same order: {agree}/{N}')
s=''.join(L1)+L2.replace('8',''); from collections import Counter
c=Counter(s); n=len(s); print('letters in block 1 + first 3 rows of block 2:',n,'IC %.4f'%(sum(v*(v-1) for v in c.values())/n/(n-1)),'vowels %.0f%%'%(100*sum(c[v] for v in 'AEIOU')/n), dict(c.most_common()))
