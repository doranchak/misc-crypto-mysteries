import re, json, sys, glob, os
d = sys.argv[1]
allc = {}
post = None
for f in sorted(glob.glob(os.path.join(d, '*'))):
    t = open(f, encoding='utf-8', errors='replace').read()
    i = t.find('window.___r = ')
    if i < 0: continue
    j = t.find('</script>', i)
    s = t[i+len('window.___r = '):j].strip().rstrip(';')
    try:
        r = json.loads(s)
    except Exception as e:
        print('fail', f, e); continue
    posts = r.get('posts', {}).get('models', {})
    for k, v in posts.items():
        if 'pkg7kr' in k: post = v
    cm = r.get('features', {}).get('comments', {}).get('models', {})
    for k, v in cm.items():
        allc[k] = v
print('POST:', json.dumps({k: post.get(k) for k in ['title','author','created','score','media','permalink','numComments','flair']} if post else None, default=str)[:3000])
def body(v):
    m = v.get('media') or {}
    rt = m.get('richtextContent') or {}
    out = []
    def walk(n):
        if isinstance(n, dict):
            if 't' in n and isinstance(n['t'], str): out.append(n['t'])
            for x in n.values(): walk(x)
        elif isinstance(n, list):
            for x in n: walk(x)
    walk(rt)
    return ' '.join(out) if out else (m.get('markdownContent') or v.get('body') or '')
res = []
for k, v in sorted(allc.items(), key=lambda kv: kv[1].get('created', 0)):
    res.append({'id': k, 'author': v.get('author'), 'created': v.get('created'), 'parent': v.get('parentId'), 'depth': v.get('depth'), 'score': v.get('score'), 'body': body(v)})
for c in res:
    print(c['id'], c['author'], c['created'], 'parent=', c['parent'], 'd=', c['depth'], 'score=', c['score'])
    print('   ', c['body'][:1500])
json.dump({'post': post, 'comments': res}, open(sys.argv[2], 'w'), indent=1, default=str)
