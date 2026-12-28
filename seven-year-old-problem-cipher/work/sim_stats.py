"""Simulate candidate ciphers on English (Gutenberg) text of length 174/175 and compare stats with the ciphertext."""
import random, re, sys
from collections import Counter
CORP='/private/tmp/claude-501/s/386591563603/scratchpad/corp/'
txt=''
for f in ['pg1342.txt','pg84.txt','pg2701.txt','pg1661.txt','pg98.txt']:
    t=open(CORP+f,encoding='utf-8',errors='ignore').read()
    t=t[t.find('*** START'):t.find('*** END')]
    txt+=re.sub('[^A-Z]','',t.upper())
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
A25='ABCDEFGHIKLMNOPQRSTUVWXYZ'
def phi(s):
    c=Counter(s); m=len(s); return sum(v*(v-1) for v in c.values())/(m*(m-1))*26
def chi2(s):
    tot=Counter(s); cols=[Counter(s[0::2]),Counter(s[1::2])]; x=0
    for ch,t in tot.items():
        for k in range(2):
            m=len(s[k::2]); e=t*m/len(s); x+=(cols[k][ch]-e)**2/e
    return x
def stats(s):
    din=sum(1 for i in range(0,len(s)-1,2) if s[i]==s[i+1])
    dst=sum(1 for i in range(1,len(s)-1,2) if s[i]==s[i+1])
    return phi(s), phi(s[0::2]), phi(s[1::2]), chi2(s), din, dst, len(set(s))
def sq(): l=list(A25); random.shuffle(l); return ''.join(l)
def pos(k): return {ch:(i//5,i%5) for i,ch in enumerate(k)}
def prep(p): return p.replace('J','I')
def playfair(p,k):
    p=prep(p); out=[]; i=0; P=pos(k); pr=[]
    while i<len(p):
        a=p[i]; b=p[i+1] if i+1<len(p) else 'X'
        if a==b: b='X'; i+=1
        else: i+=2
        pr.append((a,b))
    for a,b in pr:
        (r1,c1),(r2,c2)=P[a],P[b]
        if r1==r2: out+= [k[r1*5+(c1+1)%5],k[r2*5+(c2+1)%5]]
        elif c1==c2: out+=[k[((r1+1)%5)*5+c1],k[((r2+1)%5)*5+c2]]
        else: out+=[k[r1*5+c2],k[r2*5+c1]]
    return ''.join(out)
def twosquare(p,k1,k2):
    p=prep(p); P1,P2=pos(k1),pos(k2); out=[]
    for i in range(0,len(p)-1,2):
        (r1,c1),(r2,c2)=P1[p[i]],P2[p[i+1]]
        if r1==r2: out+=[p[i+1],p[i]] if False else [k1[r1*5+c2],k2[r2*5+c1]]
        else: out+=[k1[r1*5+c2],k2[r2*5+c1]]
    return ''.join(out)
def foursquare(p,k2,k3):
    p=prep(p); P=pos(A25); out=[]
    for i in range(0,len(p)-1,2):
        (r1,c1),(r2,c2)=P[p[i]],P[p[i+1]]
        out+=[k2[r1*5+c2],k3[r2*5+c1]]
    return ''.join(out)
def bifid(p,k,per):
    p=prep(p); P=pos(k); out=[]
    for b in range(0,len(p),per):
        blk=p[b:b+per]; rs=[P[c][0] for c in blk]; cs=[P[c][1] for c in blk]; seq=rs+cs
        out+=[k[seq[j]*5+seq[j+1]] for j in range(0,len(seq),2)]
    return ''.join(out)
def vig(p,per):
    key=[random.randrange(26) for _ in range(per)]
    return ''.join(A[(A.index(c)+key[i%per])%26] for i,c in enumerate(p))
def alt2(p):
    a1=list(A); random.shuffle(a1); a2=list(A); random.shuffle(a2)
    return ''.join((a1 if i%2==0 else a2)[A.index(c)] for i,c in enumerate(p))
def autokey_ct(p):
    k=random.randrange(26); out=[]; prev=k
    for c in p:
        x=(A.index(c)+prev)%26; out.append(A[x]); prev=x
    return ''.join(out)
gens={
 'playfair':lambda p: playfair(p,sq())[:174],
 'twosquare':lambda p: twosquare(p,sq(),sq()),
 'foursquare':lambda p: foursquare(p,sq(),sq()),
 'bifid5':lambda p: bifid(p,sq(),5),
 'bifid7':lambda p: bifid(p,sq(),7),
 'bifid10':lambda p: bifid(p,sq(),10),
 'bifidfull':lambda p: bifid(p,sq(),175),
 'vig5':lambda p: vig(p,5), 'vig10':lambda p: vig(p,10), 'vig31':lambda p: vig(p,31),
 'alt2mono':alt2, 'mono':lambda p: vig(p,1),
}
random.seed(7)
obs=stats(open('results/ciphertext.txt').read().strip())
print('observed     phi %.2f even %.2f odd %.2f chi2 %.1f din %d dst %d nlet %d'%obs)
for name,g in gens.items():
    rows=[]
    for _ in range(400):
        st=random.randrange(len(txt)-400); p=txt[st:st+200]
        c=g(p)[:174]
        rows.append(stats(c))
    import statistics as S
    m=[S.mean(r[i] for r in rows) for i in range(7)]
    sd=[S.pstdev(r[i] for r in rows) for i in range(7)]
    print('%-12s phi %.2f±%.2f even %.2f odd %.2f chi2 %.1f±%.1f din %.1f dst %.1f nlet %.1f'%(name,m[0],sd[0],m[1],m[2],m[3],sd[3],m[4],m[5],m[6]))
