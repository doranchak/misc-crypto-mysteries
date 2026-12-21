import sys
sys.path.insert(0,'work')
from josephus_search import jos
words=open('results/joint_para4.txt').read().split()[:-1]  # drop hint word
print(len(words))
for s in (2,3,4):
  for k in (2,3,4,5):
    n=(len(words)+s-1)//s
    sizes=[s]*n
    if len(words)%s: sizes[-1]=len(words)%s
    order=jos(n,k); pos=0; units={}
    for u in order: units[u]=words[pos:pos+sizes[u]]; pos+=sizes[u]
    print(s,k,' '.join(' '.join(units[u]) for u in range(n))[:300])
