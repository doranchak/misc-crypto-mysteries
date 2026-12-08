import json,sys,collections
S=sys.argv[1]
PN="pater noster qui es in caelis sanctificetur nomen tuum adveniat regnum tuum fiat voluntas tua sicut in caelo et in terra panem nostrum quotidianum da nobis hodie et dimitte nobis debita nostra sicut et nos dimittimus debitoribus nostris et ne nos inducas in tentationem sed libera nos a malo amen".split()
pos=json.load(open(S+'/work/glyphpos.json'))
words=[];cur=[]
rowlast={}
for k,i,g,x,y in pos: rowlast[k]=g
prevk=None
for k,i,g,x,y in pos:
    if prevk is not None and k!=prevk and rowlast[prevk]!='-' and cur: words.append(cur); cur=[]
    prevk=k
    if g in ('*','.'):
        if cur: words.append(cur); cur=[]
    elif g=='-': continue
    else: cur.append((k,i,g,x,y))
if cur: words.append(cur)
print(len(words),len(PN))
al=[]; bad=0
for w,p in zip(words,PN):
    r=p[::-1]
    if len(w)!=len(r): print('LEN MISMATCH',[g for *_,g,x,y in [(a[0],a[1],a[2],a[3],a[4]) for a in w]],p); bad+=1; continue
    for (k,i,g,x,y),ch in zip(w,r): al.append((k,i,g,ch,x,y))
json.dump(al,open(S+'/work/align.json','w'))
by=collections.defaultdict(collections.Counter)
for k,i,g,ch,x,y in al: by[ch][g]+=1
for ch in sorted(by): print(ch, dict(by[ch]))
