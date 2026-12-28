"""Extract post + comments from the browser-saved new-Reddit (shreddit) page and from Wayback captures.
usage: python3.11 -I extract_reddit.py SAVED_HTML OUT_JSON"""
import sys, re, html, json
def clean(fragment):
    t = re.sub(r'<br\s*/?>', '\n', fragment)
    t = re.sub(r'</p>', '\n', t)
    t = html.unescape(re.sub(r'<[^>]+>', '', t))
    return re.sub(r'\n\s*\n+', '\n\n', '\n'.join(l.strip() for l in t.split('\n'))).strip()
def attrs(tag): return dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
m = re.search(r'<shreddit-post\b[^>]*>', s, re.S); pa = attrs(m.group(0))
body = re.search(r'id="[^"]*-post-rtjson-content"[^>]*>(.*?)</div>', s, re.S)
post = {k: html.unescape(pa.get(k, '')) for k in ('id', 'post-title', 'author', 'created-timestamp', 'score', 'comment-count', 'permalink')}
post['selftext'] = clean(body.group(1)) if body else ''
comments = []
for m in re.finditer(r'<shreddit-comment\b([^>]*)>', s, re.S):
    a = attrs(m.group(1))
    if not a.get('author'): continue
    rest = s[m.end():m.end() + 30000]
    b = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>\s*</div>', rest, re.S)
    t = re.search(r'<time[^>]*datetime="([^"]+)"', rest)
    comments.append({'id': a.get('thingid'), 'parent': a.get('parentid') or post['id'], 'author': a.get('author'),
                     'depth': a.get('depth'), 'score': a.get('score'), 'created': t.group(1) if t else None,
                     'body': clean(b.group(1)) if b else ''})
json.dump({'post': post, 'comments': comments}, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(post['post-title'], len(comments), 'comments')
