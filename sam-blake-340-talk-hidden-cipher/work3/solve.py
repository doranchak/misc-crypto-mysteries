"""Sam Blake hidden cipher: encipher/decipher with the recovered three-step transposition (11 x 26 grid).
Encipher: (1) write PT along the (1,3) 2D decimation path, read rows; (2) write rows, read clockwise inward spiral
from top-left; (3) write rows, read anti-diagonals (each from its bottom-left end up to the right), diagonals in
order starting at the top-left corner."""
H,W=11,26; N=H*W
def spiral(H,W):
    sp=[];t,b,l,r=0,H-1,0,W-1
    while t<=b and l<=r:
        for c in range(l,r+1): sp.append((t,c))
        for rr in range(t+1,b+1): sp.append((rr,r))
        if t<b:
            for c in range(r-1,l-1,-1): sp.append((b,c))
        if l<r:
            for rr in range(b-1,t,-1): sp.append((rr,l))
        t+=1;b-=1;l+=1;r-=1
    return [r*W+c for r,c in sp]
def antidiag_up(H,W):
    o=[]
    for s in range(H+W-1):
        o+= [r*W+(s-r) for r in range(H-1,-1,-1) if 0<=s-r<W]
    return o
def dec2d(H,W,n,m): return [((n*i)%H)*W+(m*i)%W for i in range(H*W)]
def read(t,o): return ''.join(t[k] for k in o)
def write(t,o):
    g=[None]*len(o)
    for i,k in enumerate(o): g[k]=t[i]
    return ''.join(g)
SP,AD,DEC=spiral(H,W),antidiag_up(H,W),dec2d(H,W,1,3)
def encipher(pt): return read(read(write(pt,DEC),SP),AD)
def decipher(ct): return read(write(write(ct,AD),SP),DEC)
if __name__=='__main__':
    import sys
    ct=open(sys.argv[1]).read().replace('\n','')
    pt=decipher(ct); print(pt)
    assert encipher(pt)==ct; print('round trip OK')
    for name,o in (('decimation',DEC),('spiral',SP),('antidiag',AD)): assert sorted(o)==list(range(N)),name
