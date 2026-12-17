import sys, collections, math
src = open(sys.argv[1], encoding='utf-8').read()
P = int(sys.argv[2])
lines = [l for l in src.split('\n') if not l.startswith('#') and '■' not in l]
text = '\n'.join(lines)
latin = [c for c in text.lower() if 'a' <= c <= 'z']
# Polish letter frequencies (diacritics excluded, %)
pl = dict(a=8.91,i=8.21,o=7.75,e=7.66,z=5.64,n=5.52,r=4.69,w=4.65,s=4.32,t=3.98,c=3.96,y=3.76,k=3.51,d=3.25,p=3.13,m=2.80,u=2.50,j=2.28,l=2.10,b=1.47,g=1.42,h=1.08,f=0.30,q=0.01,v=0.02,x=0.02)
tot=sum(pl.values()); lp={k:math.log(v/tot) for k,v in pl.items()}
key=[]
for i in range(P):
    col=latin[i::P]
    best=[]
    for s in range(26):
        sc=sum(lp[chr((ord(c)-97-s)%26+97)] for c in col)
        best.append((sc,s))
    best.sort(reverse=True)
    key.append(best[0][1])
    print(i, len(col), [(chr(s+65),round(sc,1)) for sc,s in best[:3]])
print('key', ''.join(chr(k+65) for k in key))
