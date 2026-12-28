import re, json, sys, html
from html.parser import HTMLParser
p = sys.argv[1]
s = open(p, encoding='utf-8', errors='replace').read()
out = {}
m = re.search(r'<shreddit-post\b([^>]*)>', s)
attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1))) if m else {}
out['post'] = {k: html.unescape(attrs.get(k,'')) for k in ['author','created-timestamp','post-title','score','comment-count','permalink','content-href','id','post-type']}
# post body
bm = re.search(r'<div[^>]*slot="text-body"[^>]*>(.*?)</div>\s*</div>', s, re.S)
def strip(t):
    t = re.sub(r'<br\s*/?>', '\n', t); t = re.sub(r'</p>', '\n', t)
    t = re.sub(r'<[^>]+>', '', t); return html.unescape(t).strip()
out['post']['body'] = strip(bm.group(1)) if bm else ''
comments = []
for cm in re.finditer(r'<shreddit-comment\s([^>]*)>', s):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', cm.group(1)))
    start = cm.end()
    # find comment body
    b = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>', s[start:start+200000], re.S)
    ts = re.search(r'<faceplate-timeago[^>]*ts="([^"]*)"', s[start:start+20000])
    comments.append({'author': a.get('author'), 'thingid': a.get('thingid'), 'parentid': a.get('parentid'), 'depth': a.get('depth'), 'score': a.get('score'), 'created': ts.group(1) if ts else None, 'body': strip(b.group(1)) if b else None})
out['comments'] = comments
json.dump(out, open(sys.argv[2],'w'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False)[:6000])
