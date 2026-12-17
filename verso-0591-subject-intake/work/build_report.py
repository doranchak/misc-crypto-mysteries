# builds ../index.html from index.template.html: inlines the whitespace rows, the small encrypted files and the key table
import json, os, html
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
t = open(os.path.join(here, 'index.template.html'), encoding='utf-8').read()
rows = json.load(open(os.path.join(root, 'results/whitespace_rows.json')))
blobs = {}
for fn in sorted(os.listdir(os.path.join(root, 'src/site/p'))):
    p = os.path.join(root, 'src/site/p', fn)
    if fn.endswith('.txt') and os.path.getsize(p) < 8000:
        blobs[fn[:-4]] = open(p).read().strip()
summ = json.load(open(os.path.join(root, 'results/stages_summary.json')))
kr = []
for s in summ:
    chain = ' → '.join(html.escape(c) for c in s['chain'])
    kr.append(f'<tr><td>{chain}</td><td><code>{html.escape(s["normalized"])}</code></td><td><a href="src/site/p/{s["id"]}.txt"><code>{s["id"]}</code></a></td>'
              f'<td>{s["type"]}</td><td>{s["code"]} · {s["title"]}</td></tr>')
t = t.replace('/*WSROWS*/', json.dumps(rows, ensure_ascii=False)).replace('/*BLOBS*/', json.dumps(blobs)).replace('/*KEYROWS*/', '\n'.join(kr))
assert '</script' not in json.dumps(rows) + json.dumps(blobs)
open(os.path.join(root, 'index.html'), 'w', encoding='utf-8').write(t)
print('index.html written;', len(blobs), 'inline blobs;', len(rows), 'whitespace rows;', len(kr), 'key rows')
