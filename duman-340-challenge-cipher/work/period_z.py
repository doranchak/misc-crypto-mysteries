import sys, math
c=[int(x) for x in open(sys.argv[1]).read().split()]
N=len(c)
tot=0; totn=0
for i in range(N):
    for j in range(i+1,N): tot+=c[i]==c[j]; totn+=1
base=tot/totn
out=[]
for p in range(1,61):
    s=n=0
    for i in range(N):
        for j in range(i+p,N,p): s+=c[i]==c[j]; n+=1
    e=n*base; z=(s-e)/math.sqrt(e)
    out.append((p,s,n,z))
for p,s,n,z in out: print(p, s, round(s/n,4), round(z,2), '*'*int(max(0,z)))
