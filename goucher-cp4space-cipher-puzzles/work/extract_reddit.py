import sys, re, json, html
from html.parser import HTMLParser
p = sys.argv[1]
s = open(p, encoding='utf-8', errors='replace').read()
m = re.search(r'<shreddit-post[^>]*>', s)
post = m.group(0) if m else ''
attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', post))
out = {'post': {k: html.unescape(attrs.get(k,'')) for k in ['author','created-timestamp','post-title','score','comment-count','content-href','permalink','id']}}
# post body
mb = re.search(r'<div[^>]*(?:slot="text-body"|id="[^"]*-post-rtjson-content")[^>]*>(.*?)</div>\s*</div>', s, re.S)
def text(h):
    h = re.sub(r'<br\s*/?>', '\n', h)
    h = re.sub(r'</p>|</li>|</h\d>', '\n', h)
    h = re.sub(r'<a [^>]*href="([^"]*)"[^>]*>(.*?)</a>', r'\2 [\1]', h, flags=re.S)
    h = re.sub(r'<[^>]+>', '', h)
    return re.sub(r'\n\s*\n+', '\n', html.unescape(h)).strip()
out['post']['body'] = text(mb.group(1)) if mb else ''
comments = []
for cm in re.finditer(r'<shreddit-comment ([^>]*)>', s):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', cm.group(1)))
    rest = s[cm.end():cm.end()+60000]
    mc = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>\s*</div>', rest, re.S)
    mt = re.search(r'<time[^>]*datetime="([^"]*)"', rest)
    comments.append({'author': a.get('author'), 'depth': a.get('depth'), 'thingid': a.get('thingid'), 'parentid': a.get('parentid'), 'score': a.get('score'), 'time': mt.group(1) if mt else None, 'body': text(mc.group(1)) if mc else ''})
out['comments'] = comments
json.dump(out, open(sys.argv[2],'w'), indent=1, ensure_ascii=False)
print(json.dumps(out['post'], ensure_ascii=False)[:3000]); print(len(comments), 'comments')
for c in comments: print('--', c['author'], c['depth'], c['time'], c['score'], c['body'][:600])
