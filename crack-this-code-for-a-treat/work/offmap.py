import math,statistics as st
exec(open('work/segpairs.py').read().split('L2="')[0])
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3;n=len(t);LW=8
for s in range(0,n-LW+1,4):
    best=[]
    for d in range(-n+1,n):
        if abs(d)<2: continue
        if not(0<=s+d and s+d+LW<=n): continue
        v=st.mean(pmi(t[s+i],t[s+d+i]) for i in range(LW))
        best.append((v,d))
    best.sort(reverse=True)
    print(s,t[s:s+LW],' '.join(f'{d:+d}:{v:.2f}' for v,d in best[:4]))
