import sys, re, json, html
from html.parser import HTMLParser
p = sys.argv[1]; out = sys.argv[2]
s = open(p, encoding='utf-8', errors='replace').read()
def attrs(tag):
    return {m.group(1): html.unescape(m.group(3)) for m in re.finditer(r'([\w:-]+)=(["\'])(.*?)\2', tag, re.S)}
def text(fragment):
    fragment = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', fragment, flags=re.S)
    fragment = re.sub(r'<br\s*/?>', '\n', fragment)
    fragment = re.sub(r'</p>', '\n', fragment)
    t = re.sub(r'<[^>]+>', '', fragment)
    t = html.unescape(t)
    return '\n'.join(l.strip() for l in t.split('\n') if l.strip())
res = {}
m = re.search(r'<shreddit-post\b[^>]*>', s, re.S)
if m:
    a = attrs(m.group(0))
    res['post'] = {k: a.get(k) for k in ['id','post-title','author','created-timestamp','score','comment-count','content-href','permalink','subreddit-prefixed-name','post-type']}
    tb = re.search(r'<div[^>]*slot="text-body"[^>]*>(.*?)</div>\s*</div>', s, re.S)
    res['post']['body'] = text(tb.group(1)) if tb else None
cs = []
for m in re.finditer(r'<shreddit-comment\b[^>]*>', s, re.S):
    a = attrs(m.group(0))
    d = {k: a.get(k) for k in ['author','depth','thingid','parentid','score','created','permalink']}
    rest = s[m.end():]
    nxt = rest.find('<shreddit-comment ')
    seg = rest[:nxt] if nxt > 0 else rest[:50000]
    b = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>', seg, re.S)
    d['body'] = text(b.group(1)) if b else None
    ts = re.search(r'<faceplate-timeago[^>]*ts="([^"]+)"', seg)
    d['ts'] = ts.group(1) if ts else None
    cs.append(d)
res['comments'] = [c for c in cs if c.get('author')]   # saved page: comment-count 0, no real comment elements
json.dump(res, open(out,'w'), indent=1, ensure_ascii=False)
print(json.dumps(res, indent=1, ensure_ascii=False)[:8000])
