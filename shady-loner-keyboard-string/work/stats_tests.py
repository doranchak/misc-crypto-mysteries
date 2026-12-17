"""Statistical tests on the 9rmn3z string (prints only numbers)."""
import os, collections, itertools, random, math, json
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
s = open(os.path.join(root,'results','ciphertext.txt')).read().strip()
def cls3(c):
    o=ord(c)
    if 0x30<=o<=0x39: return 'D'
    if 0x21<=o<=0x2F: return 'A'
    return 'B'
runs = [(k,''.join(g)) for k,g in itertools.groupby(s, key=lambda c: 'D' if c.isdigit() else 'N')]
D=[r for k,r in runs if k=='D']; N=[r for k,r in runs if k=='N']
out={}
# 1. class mixing in non-digit runs
mixed=[r for r in N if len(set(cls3(c) for c in r))>1]
out['nondigit_runs']=len(N); out['mixed_A_B_runs']=len(mixed)
A=[r for r in N if cls3(r[0])=='A']; B=[r for r in N if cls3(r[0])=='B']
out['A_runs']=len(A); out['B_runs']=len(B)
Achars=''.join(A); Bchars=''.join(B)
out['A_chars']=len(Achars); out['B_chars']=len(Bchars)
out['A_distinct_of_15']=len(set(Achars))
bsym=[c for c in Bchars if not c.isalpha()]
out['B_symbol_distinct_of_17']=len(set(bsym)); out['B_symbols_missing']=[chr(o) for o in list(range(0x3a,0x41))+list(range(0x5b,0x61))+list(range(0x7b,0x7f)) if chr(o) not in bsym]
out['B_letter_fraction']=round(sum(c.isalpha() for c in Bchars)/len(Bchars),3)
out['B_letter_fraction_expected_uniform']=round(52/69,3)
# probability of no mixing if each non-digit char independent with p(A)=observed share
pA=len(Achars)/(len(Achars)+len(Bchars))
lp=0
for r in N:
    L=len(r); lp+=math.log10(pA**L+(1-pA)**L)
out['log10_P_no_mixing_if_chars_independent']=round(lp,1)
# 2. lengths
out['nondigit_len_hist']=dict(sorted(collections.Counter(map(len,N)).items()))
out['digit_len_hist']=dict(sorted(collections.Counter(map(len,D)).items()))
# 3. repeats within runs
out['digit_runs_with_repeat']=sum(len(set(r))<len(r) for r in D)
lp=0
for r in D:
    L=len(r); lp+=math.log10(math.perm(10,L)/10**L)
out['log10_P_all_digit_runs_distinct_uniform_with_replacement']=round(lp,1)
out['A_runs_with_repeat']=sum(len(set(r))<len(r) for r in A)
lp=0
for r in A:
    L=len(r); lp+=math.log10(math.perm(15,L)/15**L)
out['log10_P_all_A_runs_distinct_uniform']=round(lp,2)
out['B_runs_with_repeat']=[r for r in B if len(set(r))<len(r)]
# 4. digit marginals chi-square vs uniform
dc=collections.Counter(''.join(D)); n=sum(dc.values())
chi=sum((dc[d]-n/10)**2/(n/10) for d in '0123456789')
out['digit_counts']=dict(sorted(dc.items())); out['digit_chi2_df9']=round(chi,1)
# runs containing '1' vs uniform sampling w/o replacement
random.seed(7)
sim=[sum('1' in random.sample('0123456789',len(r)) for r in D) for _ in range(20000)]
out['runs_with_1']=sum('1' in r for r in D); out['runs_with_1_uniform_mean']=round(sum(sim)/len(sim),1); out['runs_with_1_uniform_max']=max(sim)
# 5. order asymmetry
big=collections.Counter(a+b for r in D for a,b in zip(r,r[1:]))
out['01_vs_10']=(big['01'],big['10']); out['17_vs_71']=(big['17'],big['71'])
# '1' at the edges vs expectation under random order
edge=sum(r[0]=='1' or r[-1]=='1' for r in D if '1' in r)
exp=sum(min(1,2/len(r)) for r in D if '1' in r)
out['1_at_edge']=edge; out['1_at_edge_expected_random_order']=round(exp,1)
# 6. repeated digit sets vs weighted random sampling with the observed marginals
def wsample(weights,k):
    pool=list(weights.items()); res=[]
    for _ in range(k):
        tot=sum(w for _,w in pool); x=random.random()*tot
        for i,(d,w) in enumerate(pool):
            x-=w
            if x<=0: res.append(d); pool.pop(i); break
        else: res.append(pool[-1][0]); pool.pop()
    return res
def nrep(runs):
    c=collections.Counter(frozenset(r) for r in runs); return sum(v-1 for v in c.values() if v>1)
obs=nrep(D)
# use per-run inclusion-calibrated weights: simple marginal counts
sims=[nrep([wsample(dict(dc),len(r)) for r in D]) for _ in range(3000)]
out['repeated_sets_obs']=obs; out['repeated_sets_weighted_sim_mean']=round(sum(sims)/len(sims),1); out['repeated_sets_weighted_sim_p_ge_obs']=round(sum(x>=obs for x in sims)/len(sims),3)
# 7. QWERTY adjacency in B-run letter pairs vs shuffled-letter control
rows=['`1234567890-=','qwertyuiop[]\\',"asdfghjkl;'",'zxcvbnm,./']
pos={}
for y,row in enumerate(rows):
    for x,ch in enumerate(row): pos[ch]=(x+0.5*y*0.5,y)
def adj(a,b):
    a=a.lower(); b=b.lower()
    if a not in pos or b not in pos or a==b: return None
    (x1,y1),(x2,y2)=pos[a],pos[b]
    return abs(x1-x2)<=1.3 and abs(y1-y2)<=1
pairs=[(a,b) for r in B for a,b in zip(r,r[1:]) if a.isalpha() and b.isalpha()]
v=[adj(a,b) for a,b in pairs]; v=[x for x in v if x is not None]
out['B_letter_pairs']=len(v); out['B_letter_pairs_qwerty_adjacent']=sum(v)
letters=[c for c in Bchars if c.isalpha()]
sim=[]
for _ in range(5000):
    rl=[random.choice(letters) for _ in range(2)]
    pass
# expected adjacency for random letter pairs drawn uniformly from a-z
al='abcdefghijklmnopqrstuvwxyz'
tot=0;cnt=0
for a in al:
    for b in al:
        r_=adj(a,b)
        if r_ is not None: tot+=1; cnt+=r_
out['adjacent_rate_random_letters']=round(cnt/tot,3)
# home-row share among lowercase letters
low=[c for c in s if c.islower()]
out['lowercase_n']=len(low); out['lowercase_home_row']=sum(c in 'asdfghjkl' for c in low)
out['letter_counts']=dict(collections.Counter(c for c in s if c.isalpha()).most_common())
json.dump(out, open(os.path.join(root,'results','stats.json'),'w'), indent=1)
for k,v in out.items(): print(k, v)
