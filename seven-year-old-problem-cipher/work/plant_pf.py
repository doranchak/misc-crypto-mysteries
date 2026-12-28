import random, re, sys, os
CORP='/private/tmp/claude-501/s/386591563603/scratchpad/corp/'
t=open(CORP+'pg1342.txt',encoding='utf-8',errors='ignore').read(); t=re.sub('[^A-Z]','',t.upper())
seed=int(sys.argv[1]); omit=sys.argv[2]; rule=int(sys.argv[3]); random.seed(seed)
alpha=[c for c in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ' if c!=omit]
G=alpha[:]; random.shuffle(G)
st=random.randrange(len(t)-500)//2*2; p=t[st:st+174].replace(omit,'C' if omit=='K' else 'S')
out=[]
for i in range(0,174,2):
    a,b=p[i],p[i+1]; ra,ca=divmod(G.index(a),5); rb,cb=divmod(G.index(b),5)
    if a==b:
        r,c=ra,ca
        if rule==0: c=(c+1)%5
        elif rule==1: r=(r+1)%5
        elif rule==2: r=(r+1)%5; c=(c+1)%5
        out+=[G[r*5+c]]*2
    elif ra==rb: out+=[G[ra*5+(ca+1)%5],G[rb*5+(cb+1)%5]]
    elif ca==cb: out+=[G[((ra+1)%5)*5+ca],G[((rb+1)%5)*5+cb]]
    else: out+=[G[ra*5+cb],G[rb*5+ca]]
print(''.join(out)); print(p,file=sys.stderr)
