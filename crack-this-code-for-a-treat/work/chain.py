import math,statistics as st
exec(open('work/segpairs.py').read().split('L2="')[0])
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3;n=len(t)
A=list(range(0,24));Z=list(range(68,92))
def best_next(cols,LW,label):
    out=[]
    for s2 in range(n):
        idx=[(cols[r],s2+r) for r in range(LW) if s2+r<n]
        if len(idx)<LW*0.75: continue
        v=st.mean(pmi(t[a],t[b]) for a,b in idx)
        out.append((round(v,3),s2))
    out.sort(reverse=True);print(label,out[:6])
def best_prev(cols,LW,label):
    out=[]
    for s2 in range(n):
        idx=[(s2+r,cols[r]) for r in range(LW) if s2+r<n]
        if len(idx)<LW*0.75: continue
        v=st.mean(pmi(t[a],t[b]) for a,b in idx)
        out.append((round(v,3),s2))
    out.sort(reverse=True);print(label,out[:6])
best_next(A,24,'after A');best_prev(Z,24,'before Z')
best_next(A[:12],12,'after A top');best_next(A[12:],12,'after A bottom')
best_prev(Z[:12],12,'before Z top');best_prev(Z[12:],12,'before Z bottom')
