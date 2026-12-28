# Binary encodings of ENDLESS along spirals / diagonals / zigzag columns
import json, string
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
vis={(c['r'],c['h']):c['vis'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]
def b(n,w): return format(n,f'0{w}b')
B64=string.ascii_uppercase+string.ascii_lowercase+string.digits+'+/'
encs={'5A1':''.join(b(ord(c)-64,5) for c in 'ENDLESS'),'5A0':''.join(b(ord(c)-65,5) for c in 'ENDLESS'),
 'b64U':''.join(b(B64.index(c),6) for c in 'ENDLESS'),'b64L':''.join(b(B64.index(c),6) for c in 'endless'),'b64C':''.join(b(B64.index(c),6) for c in 'Endless'),
 '7U':''.join(b(ord(c),7) for c in 'ENDLESS'),'7L':''.join(b(ord(c),7) for c in 'endless'),'7C':''.join(b(ord(c),7) for c in 'Endless'),
 '8U':''.join(b(ord(c),8) for c in 'ENDLESS'),'8L':''.join(b(ord(c),8) for c in 'endless'),'8C':''.join(b(ord(c),8) for c in 'Endless')}
for k in list(encs):
    w=len(encs[k])//7
    encs[k+'r']=''.join(encs[k][i:i+w][::-1] for i in range(0,len(encs[k]),w))
def ring(center,k,d0,cw):
    if k==0: return [center]
    r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k
    out=[]
    for i in range(6):
        dd=D[(d0+2+i)%6] if not cw else D[(d0-2-i)%6]
        for _ in range(k):
            out.append((r,h)); r+=dd[0]; h+=dd[1]
    return out
paths={}
for center in col:
    for d0 in range(6):
        for cw in (0,1):
            paths[('sp',center,d0,cw)]=[c for k in range(16) for c in ring(center,k,d0,cw) if c in col]
for ax in ('d1','d2'):
    gr={}
    for (r,h) in col:
        k=h+r if ax=='d1' else h-r
        gr.setdefault(k,[]).append((r,(r,h)))
    L=[[c for _,c in sorted(v)] for k,v in sorted(gr.items())]
    for bous in (0,1):
        LL=[l[::-1] if bous and i%2 else l for i,l in enumerate(L)]
        paths[(ax,bous)]=[c for l in LL for c in l]
hits=[]
for key,p in paths.items():
    for rev in (0,1):
        pp=p[::-1] if rev else p
        s1=''.join('1' if col[c]=='G' else '0' for c in pp)
        s0=s1.translate(str.maketrans('01','10'))
        for pol,s in (('G1',s1),('B1',s0)):
            for en,e in encs.items():
                if e in s: hits.append(('FULL',key,rev,pol,en,s.index(e)))
                elif e[:len(e)*4//7] in s: hits.append(('4ch',key,rev,pol,en))
print(len(hits)); print([h for h in hits if h[0]=='FULL'][:10]); print(hits[:10])
