import array, itertools
T=array.array('f'); T.frombytes(open('five.bin','rb').read())
S3="ASOPPCIT,OOTHSEMEENHPSTETAIWPNRDEOOTMENTODNIDLIATNOSTAAOBFHDKEIWEALR,LTIEFZITPUZSDERITTNIULHKHQOEOTEOMUORKBTTEEOTHLDSIMPSLAWHIKTCTDOIEOEVTPBTEASYHRNNEETOIHBOX.TDOECEIFEDINPDOPSATCDIPEHEDEXTDERWILISAFOTNOLAATSNINHIIDDEDERAWECE4A.AT0LLFCCHARA"
N=240
def score(s):
    t=[ord(c)-65 if 'A'<=c<='Z' else 26 for c in s]; sc=0
    for i in range(N-4):
        a,b,c,d,e=t[i:i+5]
        if max(a,b,c,d,e)>=26: continue
        sc+=T[(((a*26+b)*26+c)*26+d)*26+e]
    return sc
def spiral_order(W,H,start,clockwise):
    # returns list of (r,c) in spiral order starting from corner
    # generate for TL clockwise then transform
    seen=[[False]*W for _ in range(H)]
    order=[]; r=c=0; dr,dc=0,1
    for _ in range(W*H):
        order.append((r,c)); seen[r][c]=True
        nr,nc=r+dr,c+dc
        if not(0<=nr<H and 0<=nc<W and not seen[nr][nc]):
            dr,dc=dc,-dr  # turn clockwise
            nr,nc=r+dr,c+dc
        r,c=nr,nc
    # transform by start corner & direction
    out=[]
    for (r,c) in order:
        if not clockwise: r,c=c,r   # transpose -> counterclockwise starting TL going down (needs square-ish; approximate via swap dims)
        out.append((r,c))
    return order
def spiral_perm(W,H,corner,cw):
    # build order for grid H rows x W cols, starting at corner, direction cw/ccw; return index list into row-major
    seen=set(); order=[]
    r,c={0:(0,0),1:(0,W-1),2:(H-1,W-1),3:(H-1,0)}[corner]
    # initial direction
    dirs_cw=[(0,1),(1,0),(0,-1),(-1,0)]
    # starting direction depends on corner for clockwise
    start_idx={0:0,1:1,2:2,3:3}[corner]
    if cw: dl=dirs_cw; di=start_idx
    else:
        dl=[(1,0),(0,1),(-1,0),(0,-1)] if False else [(0,-1),(1,0),(0,1),(-1,0)]
        # ccw: from TL go down; use sequence down,right,up,left
        dl=[(1,0),(0,1),(-1,0),(0,-1)]; di={0:0,1:3,2:2,3:1}[corner]
        if corner==1: dl=[(0,-1),(1,0),(0,1),(-1,0)]; di=0
        if corner==2: dl=[(-1,0),(0,-1),(1,0),(0,1)]; di=0
        if corner==3: dl=[(0,1),(-1,0),(0,-1),(1,0)]; di=0
    for _ in range(W*H):
        order.append(r*W+c); seen.add((r,c))
        for t in range(2):
            dr,dc=dl[di%4]; nr,nc=r+dr,c+dc
            if 0<=nr<H and 0<=nc<W and (nr,nc) not in seen: break
            di+=1
        r,c=nr,nc
    return order
divs=[d for d in range(2,121) if N%d==0]
perms=[]
for W in divs:
    H=N//W
    for corner in range(4):
        for cw in (True,False):
            perms.append((('spiral',W,corner,cw),spiral_perm(W,H,corner,cw)))
def apply_read(s,p): return ''.join(s[i] for i in p)
def apply_write(s,p):
    g=[None]*N
    for k,i in enumerate(p): g[i]=s[k]
    return ''.join(g)
res=[]
for base in (S3,S3[::-1]):
    for name,p in perms:
        for mode,fn in (('read',apply_read),('write',apply_write)):
            s1=fn(base,p); res.append((score(s1),(name,mode)))
res.sort(reverse=True)
for r in res[:8]: print(int(r[0]),r[1])

print('----')
for base,nm in ((S3,'fwd'),(S3[::-1],'rev')):
    for name,p in perms:
        if name[1]==5:
            for mode,fn in (('read',apply_read),('write',apply_write)):
                s1=fn(base,p)
                sc=score(s1)
                if sc>150000: print(nm,name,mode,int(sc)); print(s1)
