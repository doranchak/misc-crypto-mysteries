import sys
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import pc
L1="QDYGDUETYBKQIJDNQKVIEAUJOK"
AL='ABCDEFGHIJKLMNOPQRSTUVWXYZ'
words=set()
for line in open('/private/tmp/claude-501/s/386591563603/scratchpad/t34/count_1w_top50k.txt'):
    w=line.split()[0].upper()
    if w.isalpha() and 3<=len(w)<=14: words.add(w)
for line in open('/Users/doranchak/projects/github/colossus/OxfordEnglishWords.txt'):
    w=line.strip().upper()
    if w.isalpha() and 3<=len(w)<=14: words.add(w)
words|=set("TREAT REDDIT THINKGEEK MANSA CODES CRACK PRIZE CANDY HALLOWEEN".split())
def square(w,omit):
    s=''
    for ch in w+AL:
        if ch==omit: continue
        if ch not in s: s+=ch
    return s
def pf_dec(c,sq):
    pos={ch:(i//5,i%5) for i,ch in enumerate(sq)}
    out=[]
    for i in range(0,len(c),2):
        a,b=c[i],c[i+1]
        (r1,c1),(r2,c2)=pos[a],pos[b]
        if r1==r2: out+= [sq[r1*5+(c1-1)%5],sq[r2*5+(c2-1)%5]]
        elif c1==c2: out+=[sq[((r1-1)%5)*5+c1],sq[((r2-1)%5)*5+c2]]
        else: out+=[sq[r1*5+c2],sq[r2*5+c1]]
    return ''.join(out)
res=[]
for omit in 'ZXWCFHLMPRS':
    for w in words:
        if omit in w: continue
        sq=square(w,omit)
        p=pf_dec(L1,sq); res.append((pc(p),w,omit,p))
res.sort(reverse=True)
with open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/results/l1_playfair.txt','w') as f:
    for r in res[:300]: f.write(f'{r[0]:.3f} {r[1]} omit{r[2]} {r[3]}\n')
for r in res[:10]: print(f'{r[0]:.3f} {r[1]} omit{r[2]}')
