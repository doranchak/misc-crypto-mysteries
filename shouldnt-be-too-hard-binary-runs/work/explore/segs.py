L=['226263372263212212102231235211272262633922213262472231','221111222119223123521128226263302231221232482262213211','272262123211292262132221102231223122211722621111221219']
s=''.join(L)
# segments ending at pairs whose second digit in 7890 (pair-aligned per line)
P=[]
for li,l in enumerate(L):
    for i in range(0,54,2): P.append(l[i:i+2])
segs=[];cur=[]
for p in P:
    cur.append(p)
    if p[1] in '7890': segs.append(cur);cur=[]
segs.append(cur)
for sg in segs: print(' '.join(sg))
def tobase(n,b):
    out=[]
    while n: out.append(n%b); n//=b
    return out[::-1]
print()
for sg in segs:
    for variant in (''.join(sg), ''.join(sg[1:]), ''.join(sg[:-1]), ''.join(sg[1:-1])):
        if not variant: continue
        n=int(variant)
        r=[]
        for b in (26,27):
            d=tobase(n,b)
            r.append(''.join(chr(65+x) if b==26 else (chr(64+x) if x else '_') for x in d))
        bb=bin(n)[2:]
        r.append(bb)
        print(variant, r)
