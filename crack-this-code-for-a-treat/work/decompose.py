"""Given the recovered permutation (cipher index -> plaintext index), look for a standard
double-columnar decomposition: C = ColEnc(ColEnc(P,w1,k1,dir1),w2,k2,dir2)."""
import itertools
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
C=L2+L3
P="WELLDONEYOUHAVEFOUNDTHESECRETMESSAGETEXTSUCCESSTOTWOOHNINETOPSECRETSOTHATICANCONGRATULATEYUO"
idx=[67,39,91,23,79,11,51,63,35,87,19,75,7,47,59,31,83,15,71,3,43,55,27,66,38,90,22,78,10,50,62,34,86,18,74,6,46,58,30,82,14,70,2,42,54,26,65,37,89,21,77,9,49,61,33,85,17,73,5,45,57,29,81,13,69,1,41,53,25,64,36,88,20,76,8,48,60,32,84,16,72,4,44,56,28,80,12,68,0,40,52,24]
n=92
pi=[0]*n  # pi[c] = plaintext index at cipher position c
for i,c in enumerate(idx): pi[c]=i
assert ''.join(P[pi[c]] for c in range(n))==C
def colenc_perm(n,w,order,up):
    # returns list: output position k -> input index
    rows=-(-n//w); full=n%w or w
    out=[]
    for col in order:
        h=rows if col<full else rows-1
        rr=range(h-1,-1,-1) if up else range(h)
        for r in rr: out.append(r*w+col)
    return out
def is_columnar(seq):
    # does seq (T1 position -> plaintext index) equal colenc_perm for some w1, key, dir?
    hits=[]
    for w1 in range(2,47):
        for up in (0,1):
            rows=-(-n//w1); full=n%w1 or w1
            # split seq into runs: each run must be a full column of P grid
            pos=0;order=[];ok=True;used=set()
            while pos<n:
                start=seq[pos];col=start%w1
                if col in used: ok=False;break
                h=rows if col<full else rows-1
                exp=[r*w1+col for r in (range(h-1,-1,-1) if up else range(h))]
                if seq[pos:pos+h]!=exp: ok=False;break
                order.append(col);used.add(col);pos+=h
            if ok: hits.append((w1,up,order))
    return hits
found=[]
for w2 in range(2,9):
    for order2 in itertools.permutations(range(w2)):
        for up2 in (0,1):
            s2=colenc_perm(n,w2,order2,up2)  # C[k] = T1[s2[k]]
            T1=[None]*n
            for k in range(n): T1[s2[k]]=pi[k]
            h=is_columnar(T1)
            if h: found.append((w2,order2,up2,h))
print(len(found))
for f in found[:20]: print(f)
