import sys
sys.path.insert(0,'/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/work')
from qg import pc
L1="QDYGDUETYBKQIJDNQKVIEAUJOK"
words=set()
for line in open('/private/tmp/claude-501/s/386591563603/scratchpad/t34/count_1w_top50k.txt'):
    w=line.split()[0].upper()
    if w.isalpha() and 2<=len(w)<=14: words.add(w)
for line in open('/Users/doranchak/projects/github/colossus/OxfordEnglishWords.txt'):
    w=line.strip().upper()
    if w.isalpha() and 2<=len(w)<=14: words.add(w)
extra="TREAT REDDIT THINKGEEK MANSA CODES CRACK CRACKTHISCODE PRIZE CANDY HALLOWEEN COOKIE".split()
words|=set(extra)
A=26
def dec(c,k,mode):
    out=[]
    for i,ch in enumerate(c):
        x=ord(ch)-65;y=ord(k[i%len(k)])-65
        if mode=='vig': z=(x-y)%A
        elif mode=='beau': z=(y-x)%A
        else: z=(x+y)%A
        out.append(chr(z+65))
    return ''.join(out)
def autokey(c,k,mode):
    out=[];key=list(k)
    for i,ch in enumerate(c):
        x=ord(ch)-65;y=ord(key[i])-65
        z=(x-y)%A if mode=='vig' else (y-x)%A
        out.append(chr(z+65)); key.append(chr(z+65))
    return ''.join(out)
res=[]
for w in words:
    for m in ('vig','beau','var'):
        p=dec(L1,w,m); res.append((pc(p),m,w,p))
    for m in ('vig','beau'):
        p=autokey(L1,w,m); res.append((pc(p),'auto'+m,w,p))
res.sort(reverse=True)
with open('/Users/doranchak/projects/github/misc-crypto-mysteries/crack-this-code-for-a-treat/results/l1_keyattack.txt','w') as f:
    for r in res[:500]: f.write(f'{r[0]:.3f} {r[1]} {r[2]} {r[3]}\n')
for r in res[:12]: print(f'{r[0]:.3f} {r[1]} {r[2]}')
