import sys,itertools
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import _q,FLOOR
L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
name=sys.argv[1]; w=int(sys.argv[2])
t={'L23':L2+L3,'L32':L3+L2,'L2':L2,'L3':L3}[name]
n=len(t);rows=-(-n//w);full=n%w or w
lens=[rows if c<full else rows-1 for c in range(w)]
def sc(s): return sum(_q.get(s[i:i+4],FLOOR) for i in range(len(s)-3))/(len(s)-3)
res=[]
for order in itertools.permutations(range(w)):
    cols=[None]*w;p=0
    for c in order:
        cols[c]=t[p:p+lens[c]];p+=lens[c]
    s=''.join(cols[c][r] for r in range(rows) for c in range(w) if r<lens[c])
    res.append((sc(s),order,s))
    if len(res)>5000:
        res.sort(reverse=True);res=res[:50]
res.sort(reverse=True)
for r in res[:3]: print(name,w,round(r[0],3),r[1],r[2])
