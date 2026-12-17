"""How well does 'uniform random ASCII from two code ranges' fit the non-digit runs? (Monte-Carlo p-values)"""
import os, itertools, collections, random, json, math
root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s=open(os.path.join(root,'results','ciphertext.txt')).read().strip()
runs=[''.join(g) for k,g in itertools.groupby(s, key=lambda c: c.isdigit())]
N=runs[0::2]
isA=lambda c: 0x21<=ord(c)<=0x2f
A=''.join(r for r in N if isA(r[0])); B=''.join(r for r in N if not isA(r[0]))
Aset=[chr(o) for o in range(0x21,0x30)]; Bset=[chr(o) for o in range(0x3a,0x7f)]
def chi(cnt,alph,n):
    e=n/len(alph); return sum((cnt.get(a,0)-e)**2/e for a in alph)
random.seed(4); out={}
for name,txt,alph in (('A',A,Aset),('B',B,Bset)):
    o=chi(collections.Counter(txt),alph,len(txt))
    sims=[chi(collections.Counter(random.choice(alph) for _ in txt),alph,len(txt)) for _ in range(5000)]
    out[f'{name}_chars']=len(txt); out[f'{name}_chi2']=round(o,1); out[f'{name}_p_uniform']=round(sum(x>=o for x in sims)/len(sims),3)
L=collections.Counter(len(r) for r in N)
o=sum((L[k]-len(N)/4)**2/(len(N)/4) for k in (1,2,3,4))
sims=[]
for _ in range(5000):
    c=collections.Counter(random.randint(1,4) for _ in N); sims.append(sum((c[k]-len(N)/4)**2/(len(N)/4) for k in (1,2,3,4)))
out['nondigit_len_counts']=dict(sorted(L.items())); out['nondigit_len_p_uniform_1to4']=round(sum(x>=o for x in sims)/len(sims),3)
# letters inside B: uppercase vs lowercase
out['B_upper']=sum(c.isupper() for c in B); out['B_lower']=sum(c.islower() for c in B); out['B_symbols']=sum(not c.isalpha() for c in B)
json.dump(out,open(os.path.join(root,'results','generator_fit.json'),'w'),indent=1)
for k,v in out.items(): print(k,v)
