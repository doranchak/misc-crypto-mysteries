import sys; sys.path.insert(0,'.')
from common import *
PIECES=[(0,29,'NAMI'),(29,69,'TREASURES'),(72,109,'ASINGLETEAR'),(109,134,'FIRSTLOVE'),
        (158,175,'FIRSTLOVE'),(175,213,'TERRIBLECOLD'),(216,238,'TERRIBLECOLD'),(238,266,'TREASURES'),
        (283,300,'ASINGLETEAR'),(303,326,'EARLYDEATH'),(408,442,'EARLYDEATH')]
def assemble():
    out=['.']*448
    for s,e,k in PIECES:
        p=dec(CT[s:e],k)
        for i,ch in enumerate(p): out[s+i]=ch
    return ''.join(out)
if __name__=='__main__':
    P=assemble()
    for s,e,k in PIECES: print(f'{s:3d}-{e-1:3d} {k:13s} {dec(CT[s:e],k)}')
    print(); 
    for i in range(0,448,56): print(f'{i:3d}',P[i:i+56])
