import sys; sys.path.insert(0,'work')
from transpose import jos
cw=open('results/joint_para4.txt').read().split()
target='THE DEVELOPMENT OF SPACE HABITATS WILL REQUIRE UNPRECEDENTED LEVELS OF INTERNATIONAL COOPERATION, FOSTERING A SENSE OF GLOBAL UNITY AND SHARED PURPOSE. THE PURSUIT OF'
n=64; order=jos(n,4)
for a in range(n):
  for b in range(a,n):
    sizes=[2]*n; sizes[63]=1; sizes[50]=1
    if a==b: sizes[a]-=2
    else: sizes[a]-=1; sizes[b]-=1
    if min(sizes)<0 or sum(sizes)!=len(cw): continue
    pos=0; slot={}
    for u in order: slot[u]=cw[pos:pos+sizes[u]]; pos+=sizes[u]
    txt=' '.join(w for u in range(n) for w in slot[u])
    if txt.startswith(target[:60]):
        print(a,b,sizes[a],sizes[b]); print(txt)
