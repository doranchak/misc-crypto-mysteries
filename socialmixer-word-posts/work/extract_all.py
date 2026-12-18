"""Extract every r/SocialMixer post (id, author, created, title, full text) from archived JSON and new-Reddit HTML pages."""
import json, glob, os, re, sys
def walk(x):
    stack = [x]
    while stack:
        y = stack.pop()
        if isinstance(y, dict):
            yield y; stack.extend(y.values())
        elif isinstance(y, list): stack.extend(y)
def rt_text(doc):
    lines = []
    for para in doc:
        t = ''.join(c.get('t', '') for c in para.get('c', []) if isinstance(c, dict))
        lines.append(t)
    return '\n'.join(lines)
posts = {}
def add(pid, author, created, title, text, src):
    if not text: return
    old = posts.get(pid)
    if old is None or len(text) > len(old['selftext']):
        posts[pid] = dict(id=pid, author=author, created_utc=created, title=title, selftext=text, source=src)
for fn in sorted(glob.glob(sys.argv[1] + '/*')):
    src = os.path.basename(fn)
    raw = open(fn, encoding='utf-8', errors='replace').read()
    blobs = []
    if fn.endswith('.json'):
        try: blobs.append(json.loads(raw))
        except Exception: pass
    else:
        i = raw.find('window.___r = ')
        if i >= 0:
            j = raw.find('</script>', i)
            try: blobs.append(json.JSONDecoder().raw_decode(raw[i + 14:j].strip())[0])
            except Exception as e: print('parse fail', src, e)
    for b in blobs:
        for d in walk(b):
            if d.get('kind') == 't3' and isinstance(d.get('data'), dict):
                p = d['data']
                if p.get('subreddit', '').lower() == 'socialmixer':
                    add(p['id'], p.get('author'), p.get('created_utc'), p.get('title'), p.get('selftext'), src)
            if 'richtextContent' in d.get('media', {}) if isinstance(d.get('media'), dict) else False:
                pid = d.get('id', '').replace('t3_', '')
                doc = (d['media'].get('richtextContent') or {}).get('document') or []
                created = d.get('created')
                add(pid, d.get('author'), created / 1000 if created and created > 1e11 else created, d.get('title'), rt_text(doc), src)
print(len(posts), 'posts')
json.dump(posts, open(sys.argv[2], 'w'), indent=0)
