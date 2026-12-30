import pickle,math,itertools
S=pickle.load(open('ca_stats.pkl','rb'))
q=S['q'];tot=S['tot'];wc=S['wc']
floor=math.log10(0.01/tot)
Q={k:math.log10(v/tot) for k,v in q.items()}
def qs(t):
    t=' '+t+' '
    return sum(Q.get(t[i:i+4],floor) for i in range(len(t)-3))/max(1,len(t)-3)
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
variants={'del':"JH ASZ JLKXNP FXZG CVJKTAZ ULS WJNO KJZ I AOHLDQ",
'delnoX':"JH ASZ JLKNP FXZG CVJKTAZ ULS JNO KJZ I AOHLDQ"}
keys=[w for w,n in sorted(wc.items(),key=lambda x:-x[1])[:30000] if 2<=len(w)<=10]
res=[]
for vn,ct in variants.items():
    letters=[c for c in ct if c!=' ']
    for key in keys:
        for mode in ('vig','beau','var'):
            out=[];j=0
            for c in ct:
                if c==' ': out.append(' ');continue
                k=A.index(key[j%len(key)]);x=A.index(c)
                if mode=='vig': p=(x-k)%26
                elif mode=='var': p=(x+k)%26
                else: p=(k-x)%26
                out.append(A[p]);j+=1
            p=''.join(out)
            res.append((qs(p),vn,mode,key,p))
    # progressive
    for a in range(26):
        for st in range(1,26):
            for per in ('msg','word'):
                out=[];j=0
                for c in ct:
                    if c==' ':
                        out.append(' ')
                        if per=='word': j=0
                        continue
                    out.append(A[(A.index(c)-a-st*j)%26]);j+=1
                p=''.join(out)
                res.append((qs(p),vn,'prog-%s'%per,'%d+%d'%(a,st),p))
res.sort(reverse=True)
for r in res[:25]: print('%.3f'%r[0],r[1:])
