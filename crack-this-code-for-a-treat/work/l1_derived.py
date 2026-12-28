import sys,itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import pc
exec(open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work/l1_playfair.py').read().split('res=[]')[0].replace("words=set()","words=set();_skip=1").split('for line in open')[0])
L1="QDYGDUETYBKQIJDNQKVIEAUJOK"
AL='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
keys="SUCCESS TOPSECRET SECRET WELLDONE CONGRATULATE CONGRATULATEYOU TWOOHNINE TEXTSUCCESS MESSAGE SECRETMESSAGE TREAT REDDIT MANSA THINKGEEK CHAMBRE EMANATE YOUHAVEFOUNDTHESECRETMESSAGE PRIZE CODE CRACK".split()
def square(w,omit):
    s=''
    for ch in w+AL:
        if ch==omit: continue
        if ch not in s: s+=ch
    return s
def pf_dec(c,sq):
    pos={ch:(i//5,i%5) for i,ch in enumerate(sq)}
    out=[]
    for i in range(0,len(c),2):
        a,b=c[i],c[i+1]
        if a not in pos or b not in pos: return None
        (r1,c1),(r2,c2)=pos[a],pos[b]
        if r1==r2: out+= [sq[r1*5+(c1-1)%5],sq[r2*5+(c2-1)%5]]
        elif c1==c2: out+=[sq[((r1-1)%5)*5+c1],sq[((r2-1)%5)*5+c2]]
        else: out+=[sq[r1*5+c2],sq[r2*5+c1]]
    return ''.join(out)
def kalpha(w):
    s=''
    for ch in w+AL:
        if ch not in s: s+=ch
    return s
res=[]
for k in keys:
    for omit in 'ZXWCFHLMPRS':
        p=pf_dec(L1,square(k,omit))
        if p: res.append((pc(p),'playfair',k,omit,p))
    # quagmire-ish: keyed alphabet substitution + vigenere with key k (and with other keys)
    ka=kalpha(k)
    for k2 in keys:
        for typ in ('q1','q2','q3'):
            p=''
            for i,c in enumerate(L1):
                s=k2[i%len(k2)]
                if typ=='q1':  # plain keyed, cipher straight
                    sh=(ord(s)-65); x=(AL.index(c)-sh)%26; p+=ka[x]
                elif typ=='q2':
                    sh=ka.index(s); x=(ka.index(c)-sh)%26; p+=AL[x]
                else:
                    sh=ka.index(s); x=(ka.index(c)-sh)%26; p+=ka[x]
            res.append((pc(p),typ,k,k2,p))
    # porta
    for mode in ('porta',):
        p=''
        for i,c in enumerate(L1):
            kk=(ord(k[i%len(k)])-65)//2;x=ord(c)-65
            if x<13: y=(x+kk)%13+13
            else: y=(x-13-kk)%13
            p+=chr(y+65)
        res.append((pc(p),'porta',k,'',p))
res.sort(reverse=True)
for r in res[:10]: print(round(r[0],3),r[1],r[2],r[3],r[4])
