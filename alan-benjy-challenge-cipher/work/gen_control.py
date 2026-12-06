import random, re, sys, collections
corp=open('/Users/doranchak/projects/github/misc-crypto-mysteries/(unresolved)/tibia-469-language/work/en_corpus.txt').read().upper()
words=re.findall(r"[A-Z]+",corp)
FW={'THE','OF','AND','TO','A','IN','IS','THAT','IT','WAS','HE','I','YOU','FOR','WITH','AS','HIS','ON','BE','AT','BY','HAD','NOT','BUT'}
def pick(rng,n=320):
    while True:
        i=rng.randrange(len(words)-200)
        w=words[i:i+120]
        s=''.join(w)
        if len(s)<n: continue
        # count words until n letters
        acc=0;k=0
        while acc<n: acc+=len(w[k]);k+=1
        if sum(1 for x in w[:k] if x in FW)/k>=0.25: return s[:n]
def encipher(pt,nsym,rng,mode='rotate'):
    freq=collections.Counter(corp_letters)
    tot=sum(freq.values())
    A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
    # proportional allocation with at least 1 each
    raw={c:freq[c]/tot*nsym for c in A}
    alloc={c:max(1,int(raw[c])) for c in A}
    while sum(alloc.values())<nsym:
        c=max(A,key=lambda c: raw[c]-alloc[c]); alloc[c]+=1
    while sum(alloc.values())>nsym:
        c=max((c for c in A if alloc[c]>1),key=lambda c: alloc[c]-raw[c]); alloc[c]-=1
    nums=list(range(1,nsym+1)); rng.shuffle(nums)
    hom={};i=0
    for c in A: hom[c]=nums[i:i+alloc[c]]; i+=alloc[c]
    ptr={c:0 for c in A}
    out=[]
    for ch in pt:
        h=hom[ch]
        if mode=='rotate': out.append(h[ptr[ch]%len(h)]); ptr[ch]+=1
        else: out.append(rng.choice(h))
    return out
corp_letters=''.join(words)
if __name__=='__main__':
    seed=int(sys.argv[1]); nsym=int(sys.argv[2]); mode=sys.argv[3]
    rng=random.Random(seed)
    pt=pick(rng)
    ct=encipher(pt,nsym,rng,mode)
    open(f'ctl_{nsym}_{mode}_{seed}.pt','w').write(pt)
    open(f'ctl_{nsym}_{mode}_{seed}.txt','w').write(' '.join(map(str,ct)))
    print(len(set(ct)), collections.Counter(collections.Counter(ct).values()))
