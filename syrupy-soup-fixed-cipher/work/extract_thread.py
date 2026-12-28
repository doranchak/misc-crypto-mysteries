import sys, re, json, html as H
p = sys.argv[1]
doc = open(p, encoding='utf-8', errors='replace').read()
def strip(x):
    x = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', x, flags=re.S)
    x = re.sub(r'<br\s*/?>|</p>', '\n', x)
    x = re.sub(r'<[^>]+>', '', x)
    return re.sub(r'\n\s*\n+', '\n', H.unescape(x)).strip()
out = {}
m = re.search(r'<shreddit-post\b([^>]*)>', doc)
if m:
    attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
    out['post_attrs'] = {k: H.unescape(attrs.get(k,'')) for k in ['author','post-title','created-timestamp','permalink','content-href','score','comment-count']}
mb = re.search(r'slot="text-body"[^>]*>(.*?)</div>\s*</div>', doc, re.S)
out['post_body'] = strip(mb.group(1)) if mb else None
cs = []
for m in re.finditer(r"<shreddit-comment\s([^>]*)>", doc):
    attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
    if not attrs.get('author'): continue
    rest = doc[m.end():m.end()+20000]
    t = re.search(r'slot="comment"[^>]*>(.*?)</div>', rest, re.S)
    cs.append({'author': attrs.get('author'), 'id': attrs.get('thingid'), 'parent': attrs.get('parentid'), 'depth': attrs.get('depth'), 'created': attrs.get('created'), 'score': attrs.get('score'), 'text': strip(t.group(1)) if t else None})
out['comments'] = cs
print(json.dumps(out, indent=1, ensure_ascii=False))
