exec(open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work/decompose.py').read().split('found=[]')[0])
found=[]
for w2 in range(2,47):
    for order2 in (list(range(w2)),list(range(w2))[::-1]):
        for up2 in (0,1):
            s2=colenc_perm(n,w2,order2,up2)
            T1=[None]*n
            for k in range(n): T1[s2[k]]=pi[k]
            h=is_columnar(T1)
            if h: found.append((w2,'id' if order2[0]==0 else 'rev',up2,h))
            # also the inverse direction: C = S2^-1 applied (columnar decryption as the 2nd step)
            T1b=[pi[s2[k]] for k in range(n)]
            h=is_columnar(T1b)
            if h: found.append(('dec',w2,'id' if order2[0]==0 else 'rev',up2,h))
for f in found: print(f)
print(len(found))
