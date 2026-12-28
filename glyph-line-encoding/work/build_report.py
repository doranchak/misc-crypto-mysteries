"""Build index.html from the results (run from the report folder: python3.11 -I work/build_report.py)."""
import json, html, os

os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
st = json.load(open('results/final_reading.json'))['state']
chars = json.load(open('results/characters.json'))
margins = json.load(open('results/final_margins.json'))
rstats = json.load(open('results/rerender_stats.json'))
post = json.load(open('src/reddit/post.json'))
comments = json.load(open('src/reddit/comments_saved_page.json'))
transcription = open('results/transcription.txt').read()
plain = open('results/candidate_wikipedia_2018.txt').read().strip()
decoded = ''.join(c['char'] for c in chars)
assert decoded.rstrip() == plain.upper(), 'final reading does not equal the Wikipedia text'

COLS = ['R', 'B', 'Y', 'G']
state_js = {c: ' '.join(f"{st['mid'][i][g]}{st['end'][i][g]}{st['typ'][i][g]}" for g in range(244)) for i, c in enumerate(COLS)}
E = html.escape

# ---------- key tables ----------
def cname(code):
    ch = chr(32 + code)
    return 'space' if ch == ' ' else ch

key_rows = []
for code in range(65):
    t, a, b = code // 16, (code // 4) % 4, code % 4
    if code == 64:
        t, a, b = 4, 0, 0
    ch = chr(32 + code)
    used = decoded.count(ch) if code < 64 else 0
    key_rows.append(f'<tr><td class="mono">{E(cname(code))}</td><td class="num">{32+code}</td><td class="num">{code}</td>'
                    f'<td class="num">+{a+1 if code<64 else 1}</td><td class="num">+{b+1 if code<64 else 1}</td><td class="num">+{(t+1)%4 if code==64 else t+1}</td>'
                    f'<td class="num">{used or ""}</td></tr>')
key_table = '\n'.join(key_rows)

inv = ['<tr><th>mid step, end step</th>' + ''.join(f'<th class="num">style +{t+1}{" (same)" if t == 3 else ""}</th>' for t in range(4)) + '</tr>']
for a in range(4):
    for b in range(4):
        cells = []
        for t in range(4):
            code = 16 * t + 4 * a + b
            ch = chr(32 + code)
            n = decoded.count(ch)
            cls = ' class="used"' if n else ''
            cells.append(f'<td{cls} title="code {code}, used {n}x">{E("␣" if ch == " " else ch)}</td>')
        inv.append(f'<tr><th class="num">+{a+1}, +{b+1}</th>' + ''.join(cells) + '</tr>')
inv_table = '\n'.join(inv)

# ---------- comments ----------
def cm(c):
    who = c['author']
    link = '' if who in ('[deleted]',) else f'https://www.reddit.com/user/{who}/'
    name = f'<a href="{link}">u/{E(who)}</a>' if link else E(who)
    body = '<br>'.join(E(x) for x in c['body'].split('\n'))
    return f'<div class="cmt d{c["depth"]}"><div class="small">{name} · {c["created"][:16].replace("T"," ")} UTC · score {c["score"]}</div>{body}</div>'

order = ['t1_e4hibzz', 't1_e4hyo9c', 't1_e4il6c8', 't1_e4qz0mk', 't1_e4rmlji', 't1_e4s82jh']
cdict = {c['thingid']: c for c in comments}
comments_html = '\n'.join(cm(cdict[i]) for i in order if i in cdict)

low = sorted(margins.items(), key=lambda x: x[1])[:8]
low_html = ', '.join(f'{k.split(",")[0]} glyph {k.split(",")[1]} ({v:,.0f})' for k, v in low)
med = sorted(margins.values())[len(margins) // 2]

rs_rows = '\n'.join(f'<tr><td>{E(k)}</td><td class="num">{v["mean_abs_rgb"]}</td><td class="num">{v["label_disagree_pct"]} %</td></tr>' for k, v in rstats.items())

TEMPLATE = open('work/report_template.html').read()
out = (TEMPLATE
       .replace('%%STATE%%', json.dumps(state_js))
       .replace('%%PLAIN%%', E(plain))
       .replace('%%PLAINJS%%', json.dumps(plain))
       .replace('%%KEYTABLE%%', key_table)
       .replace('%%INVTABLE%%', inv_table)
       .replace('%%COMMENTS%%', comments_html)
       .replace('%%POSTBODY%%', '<br>'.join(E(x) for x in post['body'].split('\n')))
       .replace('%%TRANSCRIPTION%%', E(transcription))
       .replace('%%LOWMARGINS%%', low_html)
       .replace('%%MEDMARGIN%%', f'{med:,.0f}')
       .replace('%%RSTATS%%', rs_rows)
       .replace('%%NCHARS%%', str(len(plain))))
open('index.html', 'w').write(out)
print('index.html', len(out))
