import sys,json,html; H=__file__.rsplit('/',2)[0]; sys.path.insert(0,H+'/work')
from data import *; from glyphs import P
K="ПРЕОБРАЖЕНИЕ"
PLAIN=["ЭТОТ ВИД ЗЛОВЕЩ","И АНГЛИЙСКИЕ ВЕСТИ","ОПОЗДАЛИ; БЕСЧУВС-","ТВЕН СЛУХ ТОГО,","КТО ДОЛЖЕН БЫЛ","УСЛЫШАТЬ, ЧТО","ЕГО ПРИКАЗ","ИСПОЛНЕН: ЧТО","РОЗЕНКРАНЦ И","ГИЛЬДЕНСТЕРН","МЕРТВ[Ы]!"]
ix={c:i for i,c in enumerate(A33)}
enc=lambda p,k:A33[(ix[p]+ix[k]+1)%33]; dec=lambda c,k:A33[(ix[c]-ix[k]-1)%33]
i=0; rows=[]
for l,p in zip(LINES,P):
    r=[];j=0
    for ch in l:
        if ch in ix:
            r.append([ch,K[i%12],dec(ch,K[i%12]),p[j][0]/1664,p[j][1]/2208]); i+=1;j+=1
        else: r.append([ch])
    rows.append(r)
# check against the intended text
got="".join(c[2] for r in rows for c in r if len(c)>1); want="".join(c for l in PLAIN for c in l if c in ix)
bad=[(a,x,y) for a,(x,y) in enumerate(zip(got,want)) if x!=y]; print('letters',i,'mismatch',bad); assert len(bad)==1 and len(got)==len(want)==128
used={}
n=0
for r in rows:
    for c in r:
        if len(c)>1: used.setdefault(n%12,set()).add(c[2]); n+=1
def table(fwd):
    o='<table class="kt"><tr><th>#</th><th>key</th><th>shift</th>'+''.join(f'<th>{a}</th>' for a in A33)+'</tr>'
    for a,k in enumerate(K):
        o+=f'<tr><td>{a+1}</td><td><b>{k}</b></td><td>{ix[k]+1}</td>'
        for x in A33:
            y=enc(x,k) if fwd else dec(x,k); pl=x if fwd else y
            u=pl in used[a]
            o+=f'<td{" class=u" if u else ""}>{y}</td>'
        o+='</tr>'
    return o+'</table>'
scan=[l.split() for l in open(H+'/results/vig_scan.txt',encoding='utf8') if l.strip()]
sc={(m,int(p)):(float(s),k) for s,m,p,k,*_ in scan}
srow=''.join(f'<tr{" class=win" if p==12 else ""}><td class=num>{p}</td><td class=num>{sc[("vig",p)][0]:.1f}</td><td class=mono>{sc[("vig",p)][1]}</td><td class=num>{sc[("beau",p)][0]:.1f}</td></tr>' for p in range(1,21))
da=open(H+'/results/dict_attack.txt',encoding='utf8').read().strip().split('\n')
drow=''.join(f'<tr{" class=win" if a==0 else ""}><td class=num>{a+1}</td><td class=num>{l.split()[0]}</td><td class=mono>{html.escape(" ".join(l.split()[1:-1]))}</td><td class=mono>{l.split()[-1]}</td></tr>' for a,l in enumerate(da[1:6]))
t=open(H+'/work/template.html',encoding='utf8').read()
for a,b in {'@@ROWS@@':json.dumps(rows,ensure_ascii=False),'@@FWD@@':table(True),'@@REV@@':table(False),'@@SCAN@@':srow,'@@DICT@@':drow,'@@DN@@':f"{int(da[0].split()[0]):,}",
  '@@CIPHER@@':"\n".join(LINES),'@@PLAIN@@':"\n".join(PLAIN)}.items(): t=t.replace(a,b)
assert '@@' not in t
open(H+'/index.html','w',encoding='utf8').write(t)
