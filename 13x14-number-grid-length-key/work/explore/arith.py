import itertools
G=[l.split() for l in open('grid.txt')]
rows=[''.join(r) for r in G]
nums={i:int(r) for i,r in enumerate(rows) if 'X' not in r}
# digitwise mod10 relations
def dm(a,b,op):
    return ''.join(str((int(x)+int(y))%10 if op=='+' else (int(x)-int(y))%10) for x,y in zip(a,b))
R=len(rows)
for i in range(R):
  for j in range(R):
    if i==j: continue
    for op in '+-':
      if 'X' in rows[i] or 'X' in rows[j]: continue
      d=dm(rows[i],rows[j],op)
      for k in range(R):
        if k in (i,j): continue
        m=sum(a==b for a,b in zip(d,rows[k]))
        if m>=6: print('digitwise',i+1,op,j+1,'~',k+1,m,d,rows[k])
# integer relations
for i in nums:
  for j in nums:
    if i>=j: continue
    for name,v in (('sum',nums[i]+nums[j]),('diff',abs(nums[i]-nums[j]))):
      s=str(v)
      for k in range(R):
        r=rows[k]
        L=min(len(s),13)
        m=max(sum(a==b for a,b in zip(s[o:],r)) for o in range(0,len(s)-10))
        if m>=7: print('int',name,i+1,j+1,'~',k+1,m,s,r)
# carries: for sums of 2 or 3 rows, compute carry digits and compare with row3
r3=rows[2]
def carries(rs):
    c=0; out=[]
    for pos in range(12,-1,-1):
        s=sum(int(r[pos]) for r in rs)+c
        c=s//10; out.append(c)
    return ''.join(map(str,out[::-1]))
best=[]
idx=[i for i in range(R) if i!=2]
for n in (2,3):
  for combo in itertools.combinations(idx,n):
    cr=carries([rows[i] for i in combo])
    # carry into position p shown above p or above p-1: compare both alignments
    for sh in (0,1):
      a=cr[sh:]+('0'*sh); 
      m=sum(x==y for x,y in zip(a,r3) if y!='X')
      best.append((m,combo,sh,cr))
best.sort(reverse=True)
print(best[:8], 'row3',r3)
