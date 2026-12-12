# Recover the per-letter Porta key (two-row model) and test whether it is periodic.
import itertools, random, json, sys
C='tak yzbm hdqoeifs ovsgf zds gsqm wm ysnqxzbp'
P='how many treasure chest are seen in memeland'
pairs='AB CD EF GH IJ KL MN OP QR ST UV WX YZ'.split()
recs=[]
for wi,(cw,pw) in enumerate(zip(C.split(),P.split())):
    for li,(c,p) in enumerate(zip(cw,pw)):
        ci,pi=ord(c)-97,ord(p)-97
        assert (ci<13)!=(pi<13)
        lo,hi=(pi,ci) if pi<13 else (ci,pi)
        r=(hi-13-lo)%13           # standard (Wikipedia) Porta row index
        # direction moved in the other row, relative to the straight partner (p+-13)
        partner=(pi+13)%26
        d=+1 if ((ci-partner)%13)==1 else -1
        vig=(ci-pi)%26
        recs.append(dict(word=wi,pos=li,p=p,c=c,porta=pairs[r],r=r,step=d,vig=chr(65+vig)))
rows=sorted(set(x['r'] for x in recs))
print('distinct Porta rows used:',[pairs[r] for r in rows])
kbits=[+1 if x['r']==1 else -1 for x in recs]
dbits=[x['step'] for x in recs]
print('Porta row per letter :',' '.join(''.join('C' if recs[i]['r']==1 else 'Y' for i in range(len(recs)) if recs[i]['word']==w) for w in range(8)))
print('step per letter      :',' '.join(''.join('+' if recs[i]['step']>0 else '-' for i in range(len(recs)) if recs[i]['word']==w) for w in range(8)))
print('Vigenere shifts      :',' '.join(''.join(recs[i]['vig'] for i in range(len(recs)) if recs[i]['word']==w) for w in range(8)))
wl=[len(w) for w in P.split()]
def best_periodic(bits,maxp=8):
    res={}
    for mode in ['letters','spaces','word']:
        for per in range(1,maxp+1):
            best=0
            for pat in itertools.product([1,-1],repeat=per):
                if mode=='letters': idx=list(range(len(bits)))
                elif mode=='spaces':
                    idx=[];k=0
                    for L in wl:
                        idx+=list(range(k,k+L)); k+=L+1
                elif mode=='word':
                    idx=[j for L in wl for j in range(L)]
                m=sum(1 for b,i in zip(bits,idx) if pat[i%per]==b)
                best=max(best,m)
            res[(mode,per)]=best
    return res
out={}
for name,bits in [('porta_row',kbits),('step',dbits)]:
    real=best_periodic(bits)
    # null: shuffled bits
    random.seed(1)
    nulls={k:[] for k in real}
    for t in range(200):
        sb=bits[:]; random.shuffle(sb)
        r=best_periodic(sb)
        for k in r: nulls[k].append(r[k])
    print(name)
    for k in sorted(real):
        ns=sorted(nulls[k]); p=sum(1 for v in ns if v>=real[k])/len(ns)
        print(f'   {k[0]:7s} period {k[1]}: best {real[k]}/37  null median {ns[len(ns)//2]}  p={p:.2f}')
        out[f'{name}:{k[0]}:{k[1]}']=dict(real=real[k],null_median=ns[len(ns)//2],p=p)
json.dump(dict(records=recs,periodic=out),open(sys.argv[1],'w'),indent=1)
