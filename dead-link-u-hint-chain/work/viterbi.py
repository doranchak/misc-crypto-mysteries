# Beam search over parses of the 277-bit string into ASCII codes written in binary
# WITHOUT leading zeros (each token starts with '1'), followed by a Caesar shift.
# Scores with a char-trigram LM built from Norvig's word counts.
import json, sys, math, collections, os
here=os.path.dirname(os.path.abspath(sys.argv[0]))
post=json.load(open(sys.argv[1]))['data'][0]['selftext'].split('\n')[0]
b=''.join('1' if t=='.----' else '0' for t in post.split())
n=len(b)
# LM
cnt=collections.Counter()
for i,line in enumerate(open(os.path.join(here,'count_1w_top50k.txt'))):
    w,c=line.split('\t'); c=int(c)
    s='  '+w+' '
    for j in range(2,len(s)):
        cnt[s[j-2:j+1]]+=c
ctx=collections.Counter()
for k,v in cnt.items(): ctx[k[:2]]+=v
ALPH='abcdefghijklmnopqrstuvwxyz '
def lp(a,b2,c):
    # map non-letters
    def m(x):
        x=x.lower()
        return x if x in ALPH else '#'
    a,b2,c=m(a),m(b2),m(c)
    if '#' in (c,): return -9.0
    if '#' in (a,b2): a,b2=' ',' '
    num=cnt.get(a+b2+c,0)+0.01
    den=ctx.get(a+b2,0)+0.27
    return math.log(num/den)
allowed=set(range(32,127))|{10}
def shift(ch,k):
    o=ord(ch)
    if 65<=o<=90: return chr((o-65+k)%26+65)
    if 97<=o<=122: return chr((o-97+k)%26+97)
    return ch
BEAM=3000
res=[]
for k in range(26):
    beams={0:[(0.0,'')]}
    for i in range(n):
        if i not in beams: continue
        cur=sorted(beams.pop(i),key=lambda x:-x[0])[:BEAM]
        for sc,txt in cur:
            if b[i]!='1': continue
            for L in range(1,8):
                if i+L>n: break
                v=int(b[i:i+L],2)
                if v not in allowed: continue
                ch=shift(chr(v),k)
                p2=('  '+txt)[-2:]
                ns=sc+lp(p2[0],p2[1],ch)
                beams.setdefault(i+L,[]).append((ns,txt+ch))
    fin=sorted(beams.get(n,[]),key=lambda x:-x[0])
    if fin:
        res.append((fin[0][0],k,fin[0][1]))
res.sort(reverse=True)
for sc,k,t in res[:5]:
    print(round(sc,1),k,repr(t))
