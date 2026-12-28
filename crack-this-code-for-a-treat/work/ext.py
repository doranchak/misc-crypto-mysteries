import statistics as st
exec(open('work/segpairs.py').read().split('L2="')[0])
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
t=L2+L3;n=len(t)
def scan(rows,colfun,label,succ=True):
    out=[]
    for s in range(-n,n):
        pairs=[]
        for k in rows:
            j=s+k
            if not(0<=j<n): break
            pairs.append((t[colfun(k)],t[j]) if succ else (t[j],t[colfun(k)]))
        else:
            v=st.mean(pmi(a,b) for a,b in pairs);out.append((round(v,3),s,''.join(t[s+k] for k in rows)))
    out.sort(reverse=True);print(label,out[:5])
rows=range(9,24)
scan(rows,lambda k:k,'succ of A (rows9-23)')
scan(rows,lambda k:16+k,'pred of B (rows9-23)',succ=False)
scan(range(0,24),lambda k:k,'succ of A (rows0-23)')
scan(range(0,9),lambda k:68+k,'pred of Z (rows0-8)',succ=False)
