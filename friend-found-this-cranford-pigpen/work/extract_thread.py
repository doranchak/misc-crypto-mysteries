import sys, re, json, html
p = sys.argv[1]
s = open(p, encoding='utf-8', errors='replace').read()
def attrs(tag): return {k: html.unescape(v) for k, v in re.findall(r'([\w-]+)="([^"]*)"', tag)}
def text(fr):
    fr = re.sub(r'<br\s*/?>', '\n', fr); fr = re.sub(r'</p>', '\n', fr)
    t = html.unescape(re.sub(r'<[^>]+>', '', fr))
    return '\n'.join(l.strip() for l in t.splitlines() if l.strip())
out = {}
m = re.search(r'<shreddit-post\b([^>]*)>', s)
a = attrs(m.group(1))
out['post'] = {k: a.get(k) for k in ['id','author','post-title','created-timestamp','score','comment-count','content-href','permalink','post-type','subreddit-prefixed-name']}
out['comments'] = []
for cm in re.finditer(r'<shreddit-comment\b([^>]*)>', s):
    a = attrs(cm.group(1))
    if 'thingid' not in a: continue
    tid = a['thingid']
    mm = re.search(r'<div[^>]*id="' + tid + r'-comment-rtjson-content"[^>]*>(.*?)</div>', s[cm.end():], re.S)
    out['comments'].append({'author': a.get('author'), 'id': tid, 'parent': a.get('parentid') or out['post']['id'], 'depth': a.get('depth'), 'score': a.get('score'), 'created': a.get('created'), 'is_op': 'is-op' in a, 'permalink': a.get('permalink'), 'body': text(mm.group(1)) if mm else None})
json.dump(out, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
