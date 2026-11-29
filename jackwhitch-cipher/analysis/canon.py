import json, sys
from ids import SEQ
# canonical arm states: 0 none, 1 outward diagonal, 2 horizontal, 3 inward diagonal
ARM = {'UL':{'U1':1,'U3':2,'U5':3}, 'UR':{'U2':1,'U4':2,'U7':3},
       'LL':{'L6':1,'L4':2,'L1':3}, 'LR':{'L7':1,'L5':2,'L3':3}}
def canon(on):
    on=set(on)
    out={}
    for b,m in ARM.items():
        v=0
        for l,s in m.items():
            if l in on: v=s
        out[b]=v
    out['cu']=1 if 'U6' in on else 0
    out['cl']=1 if 'L2' in on else 0
    return out
def load(fn):
    fit=json.load(open(fn)); gl=[]
    for r in range(1,9):
        for g in fit[str(r)]: gl.append((r,canon(g['on']),g))
    return gl
if __name__=='__main__':
    gl=load(sys.argv[1])
    for i,(r,c,g) in enumerate(gl):
        print(f"g{i+1:3d} id{SEQ[i]:>3}  UL{c['UL']} UR{c['UR']} cu{c['cu']} | LL{c['LL']} LR{c['LR']} cl{c['cl']}")
