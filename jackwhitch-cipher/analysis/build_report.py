import json, html
from collections import defaultdict, Counter
from stroke_fit import NAMES
D='/Users/doranchak/projects/github/misc-crypto-mysteries/jackwhitch-cipher/'
g=json.load(open(D+'glyphs.json'))
pat=lambda x:''.join('1' if n in x['segs'] else '0' for n in NAMES)
SLOT={'U1':((-1,0),(0,1)),'U2':((1,0),(0,1)),'U3':((-1,1),(0,1)),'U4':((1,1),(0,1)),'U5':((-1,2),(0,1)),'U6':((0,2),(0,1)),'U7':((1,2),(0,1)),
 'L1':((-1,2),(0,3)),'L2':((0,2),(0,3)),'L3':((1,2),(0,3)),'L4':((-1,3),(0,3)),'L5':((1,3),(0,3)),'L6':((-1,4),(0,3)),'L7':((1,4),(0,3))}
def svg(segs,w=34,labels=False,faint=False):
    X=lambda x:50+x*35; Y=lambda l:8+l*46
    o=f'<svg width="{w}" height="{w*2}" viewBox="0 0 100 200" style="vertical-align:middle">'
    if faint:
        for k,(a,b) in SLOT.items():
            o+=f'<line x1="{X(a[0])}" y1="{Y(a[1])}" x2="{X(b[0])}" y2="{Y(b[1])}" stroke="#ddd" stroke-width="4"/>'
    for k in segs:
        a,b=SLOT[k]; c='#c62828' if k[0]=='U' else '#1565c0'
        o+=f'<line x1="{X(a[0])}" y1="{Y(a[1])}" x2="{X(b[0])}" y2="{Y(b[1])}" stroke="{c}" stroke-width="7" stroke-linecap="round"/>'
    if labels:
        for k,(a,b) in SLOT.items():
            mx=(X(a[0])+X(b[0]))/2; my=(Y(a[1])+Y(b[1]))/2
            o+=f'<text x="{mx+4}" y="{my-3}" font-size="11" fill="#555" font-family="monospace">{k}</text>'
    return o+'</svg>'
classes=defaultdict(list)
for x in g: classes[pat(x)].append(x)
order=sorted(classes.values(), key=lambda v:v[0]['n'])
crib={1:'TH',2:'ER',3:'E_',4:'AR'}
cribpat={pat(g[n-1]):t for n,t in crib.items()}
rows=''
for i,v in enumerate(order,1):
    f=v[0]['fields']; p=pat(v[0])
    ids=sorted(set(x['help_id'] for x in v))
    rows+=f'<tr><td>{i}</td><td>{svg(v[0]["segs"],26)}</td><td class="mono">{f[0]}{f[1]}{f[2]} | {f[3]}{f[4]}{f[5]}</td><td>{len(v)}</td><td class="mono">{", ".join(str(x["n"]) for x in v)}</td><td class="mono">{", ".join(map(str,ids))}</td><td>{cribpat.get(p,"")}</td></tr>'
tops=set(tuple(x['fields'][:3]) for x in g); bots=set(tuple(x['fields'][3:]) for x in g)
conf=Counter(x['conf'] for x in g)

# ---- grid and stem strip for section 7
cellsg={}
for x in g:
    f=x['fields']
    if f[1]==3 and f[2]==1 and f[4]==3 and f[5]==0 and f[0]<=2 and f[3]<=2: cellsg.setdefault((f[0],f[3]),[]).append(x['n'])
note={(0,2):' (E␠)'}
grid='<table style="text-align:center"><tr><th>UL \\ LL</th><th>LL=0</th><th>LL=1</th><th>LL=2 (E␠ column)</th></tr>'
for ul in range(3):
    grid+=f'<tr><th>UL={ul}</th>'+''.join('<td>'+(', '.join(map(str,cellsg[(ul,ll)]))+note.get((ul,ll),'') if (ul,ll) in cellsg else '<span class="mut">—</span>')+'</td>' for ll in range(3))+'</tr>'
grid+='</table>'
rep=set(list(range(67,75))+list(range(82,90))+list(range(25,29))+list(range(101,105)))
strip='<div style="font:11px system-ui;margin:8px 0">Upper stem along the text (<span style="background:#c62828;color:#fff;padding:0 4px">red = no upper stem</span>, grey = stem present; faded = 2nd/3rd copy of a repeated block). No two red boxes touch except 39–40 and 117–118:<br>'
for r in range(1,9):
    strip+='<div style="display:flex;gap:2px;margin:2px 0"><span style="width:20px;color:#888">r%d</span>'%r
    for x in g:
        if x['row']!=r: continue
        c0=x['fields'][2]==0
        bg='#c62828' if c0 else '#e3e3dc'; col='#fff' if c0 else '#777'; op='.45' if x['n'] in rep else '1'
        strip+=f'<span style="width:24px;text-align:center;background:{bg};color:{col};opacity:{op};border-radius:3px">{x["n"]}</span>'
    strip+='</div>'
strip+='</div>'

tmpl=open('site/report_template.html').read()
out=tmpl.replace('__CLASSROWS__',rows).replace('__NCLASS__',str(len(order))).replace('__NTOPS__',str(len(tops))).replace('__NBOTS__',str(len(bots))).replace('__GRID__',grid).replace('__STEMSTRIP__',strip).replace('__CONF__',f"{conf['high']} high / {conf['medium']} medium / {conf['low']} low").replace('__ANATOMY__',svg([],150,labels=True,faint=True))
open(D+'index.html','w').write(out)
print(len(out)//1024,'KB')
