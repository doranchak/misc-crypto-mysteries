import json, collections
C=json.load(open('consts.json'))
G=[l.split() for l in open('grid.txt')]
rows=[''.join(r) for r in G]
keys={'row3':rows[2],'row4':rows[3],'row10':rows[9],'pi':C['pi'][:13],'pi1':C['pi'][1:14],'e':C['e'][1:14],'e0':C['e'][:13]}
def comb(r,k,op):
    out=''
    for a,b in zip(r,k):
        if a=='X' or b=='X': out+='X'; continue
        a,b=int(a),int(b)
        out+=str({'sub':(a-b)%10,'add':(a+b)%10,'ksub':(b-a)%10}[op])
    return out
def score(s):
    # fraction of in-row pairs valid 01-26, best phase; and skew (count of 0/1/2)
    best=0
    for ph in (0,1):
        p=[s[i:i+2] for i in range(ph,len(s)-1,2)]
        v=sum(1 for x in p if 'X' not in x and 1<=int(x)<=26)/len(p); best=max(best,v)
    return best
tab=[]
for kn,k in keys.items():
  for op in ('sub','add','ksub'):
    outs=[comb(r,k,op) for i,r in enumerate(rows)]
    for i,o in enumerate(outs):
        tab.append((score(o),kn,op,i+1,o))
tab.sort(reverse=True)
for t in tab[:20]: print(t)
