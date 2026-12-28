import sys, re, json, html
from html.parser import HTMLParser
path = sys.argv[1]; out = sys.argv[2]
s = open(path, encoding='utf-8', errors='replace').read()
def text_of(fragment):
    fragment = re.sub(r'<br\s*/?>', '\n', fragment)
    fragment = re.sub(r'</p>', '\n\n', fragment)
    t = re.sub(r'<[^>]+>', '', fragment)
    t = html.unescape(t)
    return re.sub(r'\n{3,}', '\n\n', '\n'.join(l.strip() for l in t.split('\n'))).strip()
res = {}
m = re.search(r'<shreddit-post[^>]*>', s)
attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(0)))
res['post'] = {k: html.unescape(attrs.get(k,'')) for k in ['id','post-title','author','created-timestamp','score','comment-count','permalink','post-type']}
mb = re.search(r'id="t3_92eoe8-post-rtjson-content"[^>]*>(.*?)</div>', s, re.S)
res['post']['body'] = text_of(mb.group(1)) if mb else None
# images in post
res['post']['images'] = sorted(set(re.findall(r'https://(?:preview|i)\.redd\.it/[^"\s&?]+', s)))[:20]
comments = []
for cm in re.finditer(r'<shreddit-comment [^>]*>', s):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', cm.group(0)))
    tid = a.get('thingid')
    body = None
    mm = re.search(r'id="%s-comment-rtjson-content"[^>]*>(.*?)</div>' % re.escape(tid), s[cm.end():cm.end()+200000], re.S)
    if mm: body = text_of(mm.group(1))
    comments.append({'id': tid, 'author': a.get('author'), 'created': a.get('created'), 'score': a.get('score'), 'depth': a.get('depth'), 'parent': a.get('parentid'), 'deleted': 'is-comment-deleted' in a, 'body': body})
res['comments'] = comments
json.dump(res, open(out,'w'), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False)[:6000])
