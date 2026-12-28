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
def kalpha(w):
    s=''
    for ch in w+AL:
        if ch not in s: s+=ch
    return s
res=[]
for w in words:
    ka=kalpha(w)
    for sh in range(26):
        k=ka[sh:]+ka[:sh]
        # cipher alphabet k under plain AL: decrypt c -> AL[k.index(c)]
        p1=''.join(AL[k.index(c)] for c in L1)
        # plain alphabet k, cipher AL
        p2=''.join(k[AL.index(c)] for c in L1)
        res.append((pc(p1),w,sh,'K->A',p1)); res.append((pc(p2),w,sh,'A->K',p2))
res.sort(reverse=True)
with open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/results/l1_keyword_alpha.txt','w') as f:
    for r in res[:500]: f.write(f'{r[0]:.3f} {r[1]} sh{r[2]} {r[3]} {r[4]}\n')
for r in res[:10]: print(f'{r[0]:.3f} {r[1]} sh{r[2]} {r[3]}')
