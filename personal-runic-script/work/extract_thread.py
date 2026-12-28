import sys, re, json, html
path = sys.argv[1]
s = open(path, encoding='utf-8', errors='replace').read()
out = {}
m = re.search(r'<shreddit-post\b([^>]*)>', s)
attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
out['post'] = {k: html.unescape(v) for k, v in attrs.items() if k in ('author','created-timestamp','post-title','score','comment-count','id','permalink','content-href','post-type')}
def clean(b):
    b = re.sub(r'<br\s*/?>', '\n', b); b = re.sub(r'</p>', '\n', b)
    b = re.sub(r'<[^>]+>', '', b); b = html.unescape(b)
    return re.sub(r'\n\s*\n+', '\n', b).strip()
comments = []
for cm in re.finditer(r'<shreddit-comment\b([^>]*)>', s):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', cm.group(1)))
    tid = a.get('thingid')
    if not tid: continue
    mm = re.search(r'id="%s-comment-rtjson-content"[^>]*>(.*?)</div>' % re.escape(tid), s, re.S)
    body = clean(mm.group(1)) if mm else None
    raw = mm.group(1) if mm else None
    comments.append({'author': a.get('author'), 'thingid': tid, 'parentid': a.get('parentid'), 'depth': a.get('depth'), 'score': a.get('score'), 'created': a.get('created'), 'body': body})
out['comments'] = comments
json.dump(out, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
for c in comments:
    b = c['body'] or ''
    print(c['thingid'], c['parentid'], c['depth'], c['author'], c['score'], c['created'], repr(b[:700]))
