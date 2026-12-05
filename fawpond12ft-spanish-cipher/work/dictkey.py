import sys;sys.path.insert(0,'.')
import lm, numpy as np, collections, re
ct=''.join(c for c in open('ct.txt').read() if c.isalpha())
C=np.array([ord(c)-65 for c in ct]); n=len(C)
q=open('dl/quijote.txt',encoding='utf-8').read(); a=q.find('*** START'); b=q.find('*** END')
e=open('/Users/doranchak/projects/github/misc-crypto-mysteries/vcu-sidewalk-note/work/es_corpus.txt',encoding='utf-8').read()
words=collections.Counter(lm.norm(w) for w in re.findall(r"[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]+",q[a:b]+e))
keys=[w for w,c in words.items() if 3<=len(w)<=20]
keys+=['CLAVE','SECRETO','CIFRADO','VIGENERE','ENIGMA','REDDIT','CIPHER','KEY','PASSWORD','CONTRASENA','HOLA','MEXICO','ESPANA','ESPANOL','AMOR','AMIGO','NINTENDO','POKEMON','ZELDA','YOKAIWATCH','STELLAGLOW','THINKPAD','LINUX','IPOD','WALKMAN','CODIGO','MENSAJE','LLAVE','FAWPOND']
I=np.arange(n)
W=20
def win(P):
    idx=((P[:-3]*26+P[1:-2])*26+P[2:-1])*26+P[3:]
    s=lm.Q[idx]; cs=np.concatenate([[0],np.cumsum(s)])
    return float(((cs[W-3:]-cs[:-(W-3)])/(W-3)).max()), float(s.mean())
res=[]
for k in keys:
    K=np.array([ord(c)-65 for c in k])[I%len(k)]
    for mode,P in (('vig',(C-K)%26),('beau',(K-C)%26),('var',(C+K)%26)):
        w,full=win(P); res.append((w,full,mode,k))
res.sort(reverse=True)
print('n keys',len(keys))
print('best windows',[(round(a,2),round(b,2),m,k) for a,b,m,k in res[:6]])
print('best full',[(round(b,2),m,k) for a,b,m,k in sorted(res,key=lambda r:-r[1])[:4]])
# null: same on shuffled ct
Cs=np.random.default_rng(1).permutation(C);rs=[]
for k in keys[:len(keys)]:
    K=np.array([ord(c)-65 for c in k])[I%len(k)]
    for P in ((Cs-K)%26,(K-Cs)%26,(Cs+K)%26): rs.append(win(P)[0])
print('null best window',round(max(rs),2))
