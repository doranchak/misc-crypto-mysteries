# merged glyph-class sequence from my stroke fit (patterns), used as the reference
import json
from stroke_fit import NAMES
fit=json.load(open('fit_out4.json'))
pats=[]
for r in range(1,9):
    for g in fit[str(r)]:
        pats.append(''.join('1' if n in g['on'] else '0' for n in NAMES))
# apply known fixes: g25 (U3 present) == g13 ; g27 (U6 present) == g15 ; g113 '3+' kept distinct; row8 uncertain left as is
fix={24:pats[12],26:pats[14]}
for i,p in fix.items(): pats[i]=p
cls={}
SEQ2=[]
for p in pats:
    cls.setdefault(p,len(cls)+1); SEQ2.append(cls[p])
if __name__=='__main__':
    print(len(SEQ2),len(set(SEQ2))); print(SEQ2)
