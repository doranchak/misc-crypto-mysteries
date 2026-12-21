import collections
L = open('results/ciphertext_AZ.txt').read()
s = [c for c in L if c.isalpha()]
def ic(x):
    n=len(x); c=collections.Counter(x); return sum(v*(v-1) for v in c.values())/(n*(n-1))
for p in range(1,41):
    v = sum(ic(s[i::p]) for i in range(p))/p*26
    print(p, round(v,3), end='  |  ' if p%5 else '\n')
# Kasiski: repeated trigrams+ distances
S=''.join(s)
from math import gcd
rep = collections.defaultdict(list)
for i in range(len(S)-4):
    rep[S[i:i+5]].append(i)
fac = collections.Counter()
for k,v in rep.items():
    if len(v)>1:
        for a in range(len(v)-1):
            d=v[a+1]-v[0]
            for f in range(2,61):
                if d%f==0: fac[f]+=1
print([ (k,v) for k,v in rep.items() if len(v)>1][:30])
print(fac.most_common(20))
