"""Find words whose alphabetical column ranks (ties left->right) equal the recovered 8-column key."""
import sys
KEY=[4,2,6,3,8,5,1,7]
def ranks(w):
    order=sorted(range(len(w)),key=lambda i:(w[i],i)); r=[0]*len(w)
    for k,i in enumerate(order): r[i]=k+1
    return r
hits=set()
for fn in sys.argv[1:]:
    for line in open(fn,errors='ignore'):
        w=''.join(c for c in line.strip().upper() if c.isalpha())
        if len(w)==8 and ranks(w)==KEY: hits.add(w)
print(len(hits)); print(sorted(hits))
