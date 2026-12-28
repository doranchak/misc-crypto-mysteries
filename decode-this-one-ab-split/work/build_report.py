"""Build ../index.html from ../results/solution.json and ../src/post.json"""
import json, html
sol = json.load(open('../results/solution.json'))
post = json.load(open('../src/post.json'))
E = html.escape
A, B, P = sol['A'], sol['B'], sol['plaintext_grid']
route = [tuple(x) for x in sol['route']]
clean = [(r, c) for c in range(14) for r in range(7) if c < len(P[r])]
cellct = {}
for i, (r, c) in enumerate(route): cellct[(r, c)] = i
def vis(ch): return '\u2423' if ch == ' ' else ch
# key grid table
kg = ['<table class="grid key"><tr><th></th>' + ''.join(f'<th>{c}</th>' for c in range(14)) + '</tr>']
for r in range(7):
    row = [f'<tr><th>{r}</th>']
    for c in range(14):
        if c < len(P[r]):
            i = cellct[(r, c)]
            cls = 'ok' if route[i] == clean[i] else 'slip'
            row.append(f'<td class="{cls}"><b>{E(vis(P[r][c]))}</b><small>{i}</small></td>')
        else: row.append('<td class="empty"></td>')
    kg.append(''.join(row) + '</tr>')
kg.append('</table>')
keygrid = '\n'.join(kg)
# column chunk table
C = A + B
chunks = sol['columns']; pos = 0; ct_rows = []
for j, ch in enumerate(chunks):
    want = ''.join(P[r][j] for r in range(7) if j < len(P[r]))
    ct_rows.append(f'<tr><td>{j}</td><td>{pos}–{pos+len(ch)-1}</td><td>{"A" if pos+len(ch)<=len(A) else ("B" if pos>=len(A) else "A|B")}</td>'
                   f'<td class="mono">{E(ch.replace(" ","␣"))}</td><td class="mono">{E(want.replace(" ","␣"))}</td>'
                   f'<td>{"exact" if ch==want else "slipped"}</td></tr>')
    pos += len(ch)
coltable = '\n'.join(ct_rows)
# full position map
pm = []
for i, (r, c) in enumerate(route):
    ci, cc = clean[i]
    pm.append(f'<tr><td>{i}</td><td class="mono">{E(vis(C[i]))}</td><td>{"A" if i<len(A) else "B"}{i if i<len(A) else i-len(A)}</td>'
              f'<td>({r},{c})</td><td>{r*14+c}</td><td>({ci},{cc})</td><td>{"" if (r,c)==(ci,cc) else "slip"}</td></tr>')
posmap = '\n'.join(pm)
comments = ''.join(f'<li><b>u/{E(x["author"])}</b>: {E(x["body"].splitlines()[0])}{"…" if len(x["body"].splitlines())>1 else ""}</li>' for x in post['comments'])
data = json.dumps(dict(A=A, B=B, P=P, route=route, clean=clean, literal=sol['literal_rows']), ensure_ascii=False)
page = open('template.html', encoding='utf-8').read()
for k, v in dict(KEYGRID=keygrid, COLTABLE=coltable, POSMAP=posmap, COMMENTS=comments, DATA=data,
                 CTA=E(A), CTB=E(B), PLAIN=E(sol['plaintext']), READABLE=E(sol['plaintext_readable']),
                 LITERAL=E(sol['literal'])).items():
    page = page.replace('{{' + k + '}}', v)
open('../index.html', 'w', encoding='utf-8').write(page)
print('wrote ../index.html', len(page))
