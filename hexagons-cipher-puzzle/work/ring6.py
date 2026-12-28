# Hypothesis: rings 2..9 around the centre hold k six-bit characters each (2+3+...+9 = 44)
import json, string, itertools
cells=json.load(open('results/cells.json'))
col={(c['r'],c['h']):c['c'] for c in cells}
D=[(0,2),(-1,1),(-1,-1),(0,-2),(1,-1),(1,1)]  # E NE NW W SW SE
center=(10,18)
B64=string.ascii_uppercase+string.ascii_lowercase+string.digits+'+/'
def ring_sides(center,k,d0,cw):
    # returns list of 6 sides, each list of k cells, starting at corner center+k*D[d0]
    r,h=center[0]+D[d0][0]*k, center[1]+D[d0][1]*k
    sides=[]
    for i in range(6):
        dd=D[(d0+2+i)%6] if not cw else D[(d0-2-i)%6]
        side=[]
        for _ in range(k):
            side.append((r,h)); r+=dd[0]; h+=dd[1]
        sides.append(side)
    return sides
def tochar(v,mode):
    if mode=='A1': return chr(64+v) if 1<=v<=26 else '?'
    if mode=='A0': return chr(65+v) if 0<=v<=25 else '?'
    if mode=='b64': return B64[v]
for d0 in range(6):
    for cw in (0,1):
        for pol in ('G','B'):
            for scheme in ('sym','chunk'):
                for msb in (0,1):
                    vals=[]
                    for k in range(2,10):
                        sides=ring_sides(center,k,d0,cw)
                        flat=[c for s in sides for c in s]
                        for j in range(k):
                            if scheme=='sym': cc=[sides[s][j] for s in range(6)]
                            else: cc=flat[6*j:6*j+6]
                            bits=[1 if col[c]==pol else 0 for c in cc]
                            if msb: bits=bits[::-1]
                            vals.append(int(''.join(map(str,bits)),2))
                    for mode in ('A1','A0','b64'):
                        s=''.join(tochar(v,mode) for v in vals)
                        q=s.count('?')
                        if q<=6 or s.lower().startswith('end'):
                            print(d0,cw,pol,scheme,msb,mode,q,s)
print('done')
