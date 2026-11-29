import json, sys
from ids import SEQ
fit=json.load(open(sys.argv[1]))
BL={'UL':['U1','U3','U5'],'UR':['U2','U4','U7'],'LL':['L1','L4','L6'],'LR':['L3','L5','L7']}
viol=[]
k=0
for r in range(1,9):
    for g in fit[str(r)]:
        k+=1
        on=set(g['on'])
        for b,ls in BL.items():
            c=[l for l in ls if l in on]
            if len(c)>1: viol.append((k,r,b,c))
print(len(viol),'violations'); 
for v in viol: print(v)
