import sys,json,collections
E=json.load(open(sys.argv[1])); thr=22
def ax(k,m): return (k, m+(k%2+k)//2)
step={90:(0,1),30:(1,0),150:(1,1)}
P=[e for e in E if e['med']>thr]
for n in (2,3):
  for oi in range(n):
    for oj in range(n):
        cnt=0
        for e in P:
            i,j=ax(e['k'],e['m']); di,dj=step[e['th']]
            if ((i-oi)%n==0 and (j-oj)%n==0) or ((i+di-oi)%n==0 and (j+dj-oj)%n==0): cnt+=1
        print(n,oi,oj,cnt,len(P))
