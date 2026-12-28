"""Test whether each pair is the first unused pair of a row-major (source, instruction) scan per plaintext letter.
Usage: python3.11 -I work/analyze_order.py <folder>  (prints one line per position: idx>0 = pairs skipped)"""
import sys
sys.path.insert(0,sys.argv[1]+'/work')
from decode_rules import dec_pair, CONS, VOW
L=open(sys.argv[1]+'/src/reddit-saved-page/ciphertext.txt').read().split()
l1,l2=L
l1=l1[:37]+'G'+l1[38:]  # correct the slip at position 38 (J->G)
P=''.join(dec_pair(c,k)[0] for c,k in zip(l1,l2))
# repeated pairs?
from collections import Counter
pc=Counter(zip(l1,l2)); print('distinct pairs',len(pc),'max repeat',max(pc.values()))
AL='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
def cands(p):
    return [(c,k) for c in AL for k in AL if dec_pair(c,k)[0]==p]
used=set()
for i,(c,k) in enumerate(zip(l1,l2)):
    p=dec_pair(c,k)[0]
    lst=[x for x in cands(p) if x not in used]
    idx=lst.index((c,k))
    skipped=lst[:idx]
    print(i,p,c+k,dec_pair(c,k)[1][0], 'idx',idx, 'skipped',' '.join(a+b for a,b in skipped[:8]))
    used.add((c,k))
