"""Build index.html for crack-this-code-for-a-treat (r/codes 10sokn)."""
import json,os,html
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.join(HERE,'..')
m=json.load(open(os.path.join(ROOT,'results','mapping.json')))
P=m['plaintext'];ORDER=m['order'];MAP=m['mapping']
L1="QDYGDUETYBKQIJDNQKVIEAUJOK";L2="EECDRTEACOTOACSUNNAUTTRLOOSEUSXFCNSYHTEEYTCTAO";L3="TVAOMNUSEHTPEENHEETSSWTRUNGEGHIWEDLETOOISOAOCL"
C=L2+L3
rank={c:i for i,c in enumerate(ORDER)}
cipos={}  # plain index -> cipher index
for e in MAP: cipos[e['plain_pos']]=e['cipher_pos']
# ---- static key tables
colrows=[]
for c in range(23):
    k=rank[c]; letters=''.join(P[r*23+c] for r in range(4))
    cps=[cipos[r*23+c]+1 for r in (3,2,1,0)]
    colrows.append(f'<tr><td class="num">{c+1}</td><td class="num">{k+1}</td><td class="mono">{letters}</td><td class="mono">{letters[::-1]}</td><td class="num">{cps[0]}–{cps[-1]}</td></tr>')
colorder_tbl='\n'.join(colrows)
# grid with cipher index under each letter
gr=['<tr><th></th>'+''.join(f'<th class="num">{c+1}</th>' for c in range(23))+'</tr>']
for r in range(4):
    gr.append(f'<tr><th>row {r+1}</th>'+''.join(f'<td class="kc"><b>{P[r*23+c]}</b><br><span>{cipos[r*23+c]+1}</span></td>' for c in range(23))+'</tr>')
grid_tbl='\n'.join(gr)
# cipher -> plain index
cr=[]
for start in range(0,92,23):
    cr.append('<tr><th class="num">'+f'{start+1}–{start+23}'+'</th>'+''.join(f'<td class="kc"><b>{C[k]}</b><br><span>{MAP[k]["plain_pos"]+1}</span></td>' for k in range(start,start+23))+'</tr>')
c2p_tbl='\n'.join(cr)
# discovery table: 12 rows x 7 + extras
cols7=[(28,'t29–40'),(80,'t81–92'),(12,'t13–24'),(68,'t69–80'),(0,'t1–12'),(40,'t41–52'),(52,'t53–64')]
disc=[]
for r in range(12):
    left=C[64+r-8] if r>=8 else ''
    right=C[24+r] if r<=3 else ''
    mid=''.join(C[s+r] for s,_ in cols7)
    disc.append(f'<tr><td class="num">{r}</td><td class="mono x">{left}</td>'+''.join(f'<td class="mono">{ch}</td>' for ch in mid)+f'<td class="mono x">{right}</td></tr>')
disc_tbl='\n'.join(disc)
DATA=json.dumps(dict(C=C,L1=L1,ORDER=ORDER,P=P))
tpl=open(os.path.join(HERE,'report_template.html')).read()
out=tpl.replace('%%COLORDER%%',colorder_tbl).replace('%%GRIDTBL%%',grid_tbl).replace('%%C2PTBL%%',c2p_tbl).replace('%%DISC%%',disc_tbl).replace('%%DATA%%',DATA)
open(os.path.join(ROOT,'index.html'),'w').write(out)
print('ok',len(out))
