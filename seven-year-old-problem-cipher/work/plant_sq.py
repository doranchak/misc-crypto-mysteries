import random, re, sys
CORP='/private/tmp/claude-501/s/386591563603/scratchpad/corp/'
t=open(CORP+'pg1342.txt',encoding='utf-8',errors='ignore').read(); t=re.sub('[^A-Z]','',t.upper())
model=sys.argv[1]; seed=int(sys.argv[2]); omit=(sys.argv[3] if len(sys.argv)>3 else 'K')
random.seed(seed)
alpha=[c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c!=omit]
def rnd(): l=alpha[:]; random.shuffle(l); return l
st=random.randrange(len(t)-500); LEN=int(__import__("os").environ.get("LEN","174")); p=t[st:st+LEN].replace(omit,'I' if omit=='J' else 'C')
if model=='fs': S1=S4=alpha; S2=rnd(); S3=rnd()
elif model=='fsk': S1=rnd(); S4=rnd(); S2=rnd(); S3=rnd()
elif model=='tsh': L=rnd(); R=rnd(); S1=S3=L; S2=S4=R
elif model=='bf2': G=rnd(); S1=S2=S3=S4=G
elif model=='tsv': T=rnd(); B=rnd(); S1=S2=T; S3=S4=B
pos=lambda S,c: S.index(c)
out=[]
if model=='bf2':
    for i in range(0,LEN,2):
        r1,c1=divmod(G.index(p[i]),5); r2,c2=divmod(G.index(p[i+1]),5); out+=[G[r1*5+r2],G[c1*5+c2]]
else:
  for i in range(0,LEN,2):
    a=pos(S1,p[i]); b=pos(S4,p[i+1]); ra,cb=divmod(a,5); rb,ca=divmod(b,5)
    out+=[S2[ra*5+ca],S3[rb*5+cb]]
print(''.join(out)); print(p,file=sys.stderr); print('/'.join(''.join(x) for x in (S1,S2,S3,S4)),file=sys.stderr)
