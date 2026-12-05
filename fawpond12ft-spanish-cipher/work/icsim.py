import sys;sys.path.insert(0,'.')
import lm, numpy as np, random, collections
q=open('dl/quijote.txt',encoding='utf-8').read(); a=q.find('*** START'); b=q.find('*** END')
raw=q[a:b]
T=lm.norm(raw)
def ic(s):
    c=collections.Counter(s);n=len(s);return sum(v*(v-1) for v in c.values())/(n*(n-1))
rng=random.Random(5)
A='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
MORSE={'A':'.-','B':'-...','C':'-.-.','D':'-..','E':'.','F':'..-.','G':'--.','H':'....','I':'..','J':'.---','K':'-.-','L':'.-..','M':'--','N':'-.','O':'---','P':'.--.','Q':'--.-','R':'.-.','S':'...','T':'-','U':'..-','V':'...-','W':'.--','X':'-..-','Y':'-.--','Z':'--..'}
import unicodedata,re
words=[lm.norm(w) for w in raw.split()]; words=[w for w in words if w]
def fm(nletters=123):
    i=rng.randrange(len(words)-200); s=''
    j=i
    while len(s)<3*nletters+10:
        s+='x'.join(MORSE[c] for c in words[j])+'xx'; j+=1
    s=s[:3*nletters]
    trip=[s[k:k+3] for k in range(0,len(s),3)]
    import itertools
    alltrip=[''.join(t) for t in itertools.product('.-x',repeat=3) if ''.join(t)!='xxx']
    perm=A[:];rng.shuffle(perm := list(A))
    m=dict(zip(alltrip,perm))
    return ''.join(m.get(t,'?') for t in trip)
def rand(): return ''.join(rng.choice(A) for _ in range(123))
def vig(p):
    i=rng.randrange(len(T)-200);P=T[i:i+123];K=[rng.randrange(26) for _ in range(p)]
    return ''.join(A[(ord(c)-65+K[j%p])%26] for j,c in enumerate(P))
def autokey():
    i=rng.randrange(len(T)-200);P=T[i:i+123];K=[rng.randrange(26) for _ in range(5)]
    out=[];
    for j,c in enumerate(P):
        k=K[j] if j<5 else ord(P[j-5])-65
        out.append(A[(ord(c)-65+k)%26])
    return ''.join(out)
for name,f in [('random',rand),('fracmorse',fm),('vig7',lambda:vig(7)),('vig13',lambda:vig(13)),('vig50',lambda:vig(50)),('autokey5',autokey)]:
    v=np.array([ic(f()) for _ in range(400)])
    print(f'{name:10s} mean {v.mean():.4f} sd {v.std():.4f}  P(<=0.036) {np.mean(v<=0.0360):.3f}')
