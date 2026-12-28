G=[l.split() for l in open('grid.txt')]
rows=[''.join(r) for r in G]
import string
def tob(n,b):
    d=[]
    while n: d.append(n%b); n//=b
    return d[::-1]
for r in rows:
    if 'X' in r: continue
    out=[]
    for rr in (r,r[::-1]):
        n=int(rr)
        for b in (26,27,36):
            d=tob(n,b)
            for a0 in (0,1):
                if b==36: s=''.join('0123456789abcdefghijklmnopqrstuvwxyz'[x] for x in d)
                elif b==27: s=''.join((' '+string.ascii_uppercase)[x] if a0 else (string.ascii_uppercase+' ')[x] for x in d)
                else: s=''.join(string.ascii_uppercase[(x-a0)%26] for x in d)
                out.append(f'{b}/{a0}:{s}')
    print(r,' | '.join(out[:6]))
