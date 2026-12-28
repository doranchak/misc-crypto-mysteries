# Extract post metadata + comments from the saved Reddit page (no scripts executed; regex only).
import re, html, json, sys
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
post = re.search(r'<shreddit-post\b([^>]*)>', s).group(1)
meta = {k: (re.search(k + r'="([^"]*)"', post) or [None, None])[1] for k in ['permalink', 'content-href', 'created-timestamp', 'post-title', 'author', 'score', 'comment-count']}
out = []
for m in re.finditer(r'<shreddit-comment\b([^>]*)>', s):
    a = m.group(1)
    g = lambda k: (re.search(k + r'="([^"]*)"', a) or [None, None])[1]
    tid = g('thingid')
    if not tid: continue
    seg = s[m.end():m.end() + 20000]
    c = re.search(r'<div[^>]*id="' + tid + r'-comment-rtjson-content"[^>]*>(.*?)</div>', seg, re.S)
    txt = html.unescape(re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', c.group(1)))).strip() if c else ''
    links = re.findall(r'href="(https?://[^"]+)"', c.group(1)) if c else []
    out.append(dict(id=tid, parent=g('parentid'), author=g('author'), depth=g('depth'), created=g('created'), text=txt, links=links))
json.dump(dict(post=meta, comments=out), open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(meta, len(out))
