import math,statistics as st
exec(open('work/segpairs.py').read().split('L2="')[0])
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3;n=len(t)
# good bigram = english bigram freq rank within top 200
bg=sorted(lp.items(),key=lambda x:-x[1]);good=set(k for k,v in bg[:220])
runs=[]
for d in range(1,n):
  for sign in (1,-1):
    # pairs (t[i], t[i+d]) if sign==1 else (t[i+d], t[i])
    i=0
    cur=[]
    for i in range(n-d):
        bgm=(t[i]+t[i+d]) if sign==1 else (t[i+d]+t[i])
        if bgm in good: cur.append(i)
        else:
            if len(cur)>=7: runs.append((len(cur),d*sign,cur[0],cur[-1]))
            cur=[]
    if len(cur)>=7: runs.append((len(cur),d*sign,cur[0],cur[-1]))
runs.sort(reverse=True)
for L,d,a,b in runs[:30]:
    if d>0: pr=' '.join(t[i]+t[i+d] for i in range(a,b+1)); print(L,f'd={d:+d}',f'{a}..{b} -> {a+d}..{b+d}',pr)
    else: pr=' '.join(t[i-d]+t[i] for i in range(a,b+1)); print(L,f'd={d:+d}',f'{a-d}..{b-d} -> {a}..{b}',pr)
