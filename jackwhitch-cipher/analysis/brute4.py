import itertools, json
from canon import load
gl=load('fit_out4.json')
cr=[(0,'T','H'),(1,'E','R'),(2,'E','_'),(3,'A','R')]
F=['UL','UR','cu','LL','LR','cl']
cs=[[gl[gi][1][f] for f in F] for gi,_,_ in cr]   # 4 x 6
arms=[0,1,3,4]; stems=[2,5]
def arm_ok(states,Pi,Pj):
    # states: tuple of 4 crib states; Pi,Pj: 4-bit patterns -> list over cribs
    m={}
    for t in range(4):
        pair=((Pi>>t)&1,(Pj>>t)&1)
        s=states[t]
        if s in m and m[s]!=pair: return False
        m[s]=pair
    if len(set(m.values()))!=len(m): return False
    return True
def stem_ok(states,P):
    pat=[(P>>t)&1 for t in range(4)]
    m={}
    for t in range(4):
        s=states[t]
        if s in m and m[s]!=pat[t]: return False
        m[s]=pat[t]
    if len(set(m.values()))!=len(m): return False
    return True
hits=[]
configs=0
for swap in (0,1):
  for o in (0,1):
    for s in range(0,33):
      for b in range(20,41):
        def v(ch): return s if ch=='_' else ord(ch)-65+o
        t=[]
        for _,c1,c2 in cr:
            a,bb=(v(c1),v(c2)) if not swap else (v(c2),v(c1))
            t.append(b*a+bb)
        if max(t)>=1024 or min(t)<0: continue
        configs+=1
        P=[sum(((t[ci]>>k)&1)<<ci for ci in range(4)) for k in range(10)]
        # backtrack
        armstates=[tuple(cs[ci][f] for ci in range(4)) for f in arms]
        stemstates=[tuple(cs[ci][f] for ci in range(4)) for f in stems]
        # count assignments
        found=0
        def rec(ai, used):
            global found
            if ai<4:
                for i in range(10):
                    if i in used: continue
                    for j in range(10):
                        if j==i or j in used: continue
                        if arm_ok(armstates[ai],P[i],P[j]):
                            rec(ai+1, used|{i,j})
            else:
                rem=[k for k in range(10) if k not in used]
                # two remaining positions to two stems (either order)
                for (x,y) in ((rem[0],rem[1]),(rem[1],rem[0])):
                    if stem_ok(stemstates[0],P[x]) and stem_ok(stemstates[1],P[y]):
                        found+=1
        rec(0,frozenset())
        if found: hits.append((swap,o,s,b,found))
print(configs,'configs;',len(hits),'feasible')
for h in hits[:40]: print(h)
