import json, re, html, glob, os
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
d = json.load(open(B+'/src/cp4space/posts_cat5.json')) + [json.load(open(B+'/src/cp4space/extra_3127.json'))]
def text(h):
    h = re.sub(r'<br\s*/?>', '\n', h)
    h = re.sub(r'</p>|</li>|</h\d>|</pre>|</div>', '\n', h)
    h = re.sub(r'<img [^>]*src="([^"]*)"[^>]*>', r'[IMG \1]', h)
    h = re.sub(r'<a [^>]*href="([^"]*)"[^>]*>(.*?)</a>', r'\2 [\1]', h, flags=re.S)
    h = re.sub(r'<[^>]+>', '', h)
    return re.sub(r'\n\s*\n+', '\n', html.unescape(h)).strip()
inv = []
os.makedirs(B+'/src/puzzles', exist_ok=True)
for p in d:
    t = html.unescape(p['title']['rendered'])
    m = re.match(r'Cipher (\d+): (.*)', t)
    n = int(m.group(1)); title = m.group(2)
    c = p['content']['rendered']
    imgs = re.findall(r'<img [^>]*src="([^"]*)"', c)
    links = re.findall(r'<a [^>]*href="([^"]*)"', c)
    com = json.load(open(B+f'/src/cp4space/comments/c_{p["id"]}.json'))
    body = text(c)
    ctext = '\n'.join(f'--- comment {x["id"]} by {x["author_name"]} {x["date"]} parent={x["parent"]}\n{text(x["content"]["rendered"])}' for x in sorted(com, key=lambda x: x['date']))
    open(B+f'/src/puzzles/{n:02d}.txt','w').write(f'Cipher {n}: {title}\n{p["date"]}\n{p["link"]}\n\n{body}\n\n=== COMMENTS ({len(com)}) ===\n{ctext}\n')
    inv.append(dict(n=n, title=title, date=p['date'], url=p['link'], wpid=p['id'], imgs=imgs, links=links, ncomments=len(com)))
inv.sort(key=lambda x: x['n'])
json.dump(inv, open(B+'/results/inventory.json','w'), indent=1)
for x in inv: print(x['n'], x['title'][:30], len(x['imgs']), x['ncomments'])
