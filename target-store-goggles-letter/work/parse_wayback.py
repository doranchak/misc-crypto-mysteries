# Parse new-Reddit Wayback pages (window.___r JSON) and extract post + comments
import json, re, sys, glob, os
out = {}
post = None
for fn in sorted(glob.glob(os.path.join(sys.argv[1], '*.html'))):
    s = open(fn, encoding='utf-8', errors='replace').read()
    i = s.find('window.___r = ')
    if i < 0:
        print('no state', fn); continue
    j = s.find('</script>', i)
    blob = s[i+len('window.___r = '):j].rstrip().rstrip(';')
    try:
        d = json.loads(blob)
    except Exception as e:
        print('json fail', fn, e); continue
    cm = d.get('features', {}).get('comments', {}).get('models', {})
    for k, v in cm.items():
        def rt2txt(doc):
            if doc is None: return ''
            parts = []
            def walk(n):
                if isinstance(n, dict):
                    if 't' in n and isinstance(n['t'], str): parts.append(n['t'])
                    for kk in ('c',):
                        if kk in n: walk(n[kk])
                    if n.get('e') in ('par',): parts.append('\n')
                elif isinstance(n, list):
                    for x in n: walk(x)
            walk(doc.get('document', doc))
            return ''.join(parts).strip()
        body = v.get('media', {}).get('richtextContent') if v.get('media') else None
        out[k] = dict(id=k, author=v.get('author'), created=v.get('created'), parentId=v.get('parentId'),
                      score=v.get('score'), depth=v.get('depth'), permalink=v.get('permalink'),
                      body=rt2txt(body) if body else (v.get('bodyMD') or ''), deleted=v.get('deletedBy'))
    pm = d.get('posts', {}).get('models', {})
    for k, v in pm.items():
        if 'te0mne' in k and post is None:
            post = {kk: v.get(kk) for kk in ('id','title','author','created','score','numComments','permalink','flair','domain')}
            post['media'] = v.get('media')
res = dict(post=post, comments=sorted(out.values(), key=lambda c: c['created'] or 0))
json.dump(res, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(len(out), 'comments')
