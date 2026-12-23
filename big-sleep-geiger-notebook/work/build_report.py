"""Writes ../index.html (tables filled in from the transcription and results)."""
import sys,os,json,html; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); sys.dont_write_bytecode=True
from pages import *
R=lambda f: json.load(open(H+"/../results/"+f))
al=R("alignment.json"); tc=R("table_copy.json"); st=R("stats.json"); ms=R("masc_test.json")
letters_cells={}
for r,row in TABLE.items():
    for i,c in enumerate(row,1): letters_cells.setdefault(c,[]).append((r,i))
grid="<tr><th>1</th>"+"".join(f"<th>{i}</th>" for i in range(1,13))+"<th class='x'>(13)</th></tr>"
for r,row in TABLE.items(): grid+=f"<tr><th>{r}</th>"+"".join(f"<td data-r='{r}' data-c='{i}'>{c}</td>" for i,c in enumerate(row,1))+("" if len(row)==13 else "<td class='none'></td>")+"</tr>"
l2c="".join(f"<tr><td class='mono'><b>{c}</b></td><td class='mono'>{', '.join(f'{r}/{k}' for r,k in letters_cells[c]) if c in letters_cells else '<i>not in the table</i>'}</td><td class='num'>{sum(block(i).count(c) for i in (1,2))}</td><td class='num'>{sum(block(i).count(c) for i in (3,4,5,6))}</td><td class='num'>{block(0).count(c)}</td><td class='num'>{''.join(letters(x) for x in SALTER_TEXT).count(c)}</td></tr>" for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ")
runs="".join("<tr><td class='mono'><b>%s</b></td><td>%s</td><td class='mono small'>%s</td></tr>"%(w["word"],"; ".join("<b class='mono'>%s</b> = %s"%("".join(TABLE[a][b-1] for a,b in x["cells"]),x["note"]) for x in w["runs"])," ".join(f"{a}/{b}" for x in w["runs"] for a,b in x["cells"])) for w in al)
def p(x):
    x=float(x); return f"{x:.2f}" if x>=.095 else f"{x:.3f}" if x>=.001 else f"{x*1e5:.1f} × 10⁻⁵"
tcr="".join(f"<tr><td>{html.escape(x['block'])}</td><td class='num'>{x['hits']} of {x['pairs']}</td><td class='num'>{x['shuffle_mean']}</td><td class='num'>{p(x['p_shuffle'])}</td><td class='num'>{x['table_mean']}</td><td class='num'>{p(x['p_table'])}</td></tr>" for x in tc if x["skip"]==0)
nm={"salter":"Salter message","stern1":"Sternwood block 1","both":"both together"}
mr="".join(f"<tr><td>{nm[x['text']]}</td><td class='num'>{x['letters']}</td><td class='num'>{x['real']:.1f}</td><td class='num'>{x['null_mean']:.1f} (max {x['null_max']:.1f})</td><td class='num'>{x['control_mean']:.1f} (min {x['control_min']:.1f})</td><td class='num'>{x['controls_solved']} of 20</td></tr>" for k,x in ms.items() if x["table"]=="english27.bin")
sr="".join(f"<tr><td>{k}</td><td class='num'>{v['n']}</td><td class='num'>{v['IC']:.4f}</td><td class='num'>{v['vowels']*100:.0f}%</td><td class='mono'>{v['missing']}</td><td class='mono'>{' '.join(a+str(b) for a,b in v['top'][:6])}</td></tr>" for k,v in st.items() if k!="column drift")
t=open(H+"/template.html").read()
for k,v in dict(GRID=grid,L2C=l2c,RUNS=runs,TCR=tcr,MASC=mr,STATS=sr,ALIGN=json.dumps([[w["word"],[x["cells"] for x in w["runs"]]] for w in al]),TABLEJS=json.dumps({str(k):v for k,v in TABLE.items()})).items(): t=t.replace("{{%s}}"%k,v)
assert "{{" not in t; open(H+"/../index.html","w").write(t); print(len(t))
