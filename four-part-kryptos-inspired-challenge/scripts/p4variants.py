import sys, math, array
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/four-part-kryptos-inspired-challenge')
exec(open('p4solve.py').read().split("# initial segmentation")[0])
toks=open('p4_tokens_hc.txt').read().split()
ns=decode(toks)
def spiral_var(W,H,corner,cw):
    seen=set(); order=[]
    r,c={0:(0,0),1:(0,W-1),2:(H-1,W-1),3:(H-1,0)}[corner]
    # directions: for cw starting along row from corner... build generic: choose initial direction
    if cw:
        dl={0:[(0,1),(1,0),(0,-1),(-1,0)],1:[(1,0),(0,-1),(-1,0),(0,1)],2:[(0,-1),(-1,0),(0,1),(1,0)],3:[(-1,0),(0,1),(1,0),(0,-1)]}[corner]
    else:
        dl={0:[(1,0),(0,1),(-1,0),(0,-1)],1:[(0,-1),(1,0),(0,1),(-1,0)],2:[(-1,0),(0,-1),(1,0),(0,1)],3:[(0,1),(-1,0),(0,-1),(1,0)]}[corner]
    di=0
    for _ in range(W*H):
        order.append(r*W+c); seen.add((r,c))
        for t in range(2):
            dr,dc=dl[di%4]; nr,nc=r+dr,c+dc
            if 0<=nr<H and 0<=nc<W and (nr,nc) not in seen: break
            di+=1
        r,c=nr,nc
    return order
res=[]
for rev in (0,1):
    seq=ns[::-1] if rev else ns
    for corner in range(4):
        for cw in (True,False):
            order=spiral_var(5,8,corner,cw)
            out=[]
            for b in range(len(seq)//40):
                blk=seq[b*40:(b+1)*40]; out+=[blk[i] for i in order]
            out+=seq[(len(seq)//40)*40:]
            res.append((int(score(out)),rev,corner,cw,''.join(ALPHA[x] for x in out)))
res.sort(reverse=True)
for r in res[:4]: print(r[:4]); print(r[4])
