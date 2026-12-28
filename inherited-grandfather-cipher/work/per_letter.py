import sys
sys.path.insert(0,sys.argv[1]+'/work')
from decode_rules import dec_pair, CONS, VOW
from collections import Counter, defaultdict
l1,l2=open(sys.argv[1]+'/src/reddit-saved-page/ciphertext.txt').read().split()
pc=Counter(zip(l1,l2)); print('repeated pairs',[(a+b,n) for (a,b),n in pc.items() if n>1])
d=defaultdict(list)
for i,(c,k) in enumerate(zip(l1,l2)):
    p,r=dec_pair(c,k); d[p].append((i,c,k,r))
for p in sorted(d):
    print(p, ' '.join(f"{c}{k}{'*' if r=='shift' else ''}" for i,c,k,r in d[p]))
