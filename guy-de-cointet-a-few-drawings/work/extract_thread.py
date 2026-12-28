"""Extract post text, gallery order and comments from the browser-saved shreddit page.
Usage: python3.11 -I extract_thread.py <saved.html> <out.json>
"""
import sys, re, json, html as H

src, out = sys.argv[1], sys.argv[2]
t = open(src, encoding='utf-8', errors='replace').read()

def attrs(tag):
    return {k: H.unescape(v) for k, v in re.findall(r'([\w-]+)="([^"]*)"', tag)}

def strip(s):
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'</p>', '\n\n', s)
    s = re.sub(r'</li>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = H.unescape(s)
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n\s*\n+', '\n\n', s)
    return s.strip()

post_tag = re.search(r'<shreddit-post\s[^>]*>', t).group(0)
pa = attrs(post_tag)
post = {k: pa.get(k) for k in ['id', 'post-title', 'author', 'created-timestamp', 'score', 'comment-count', 'content-href', 'permalink']}

m = re.search(r'<div[^>]*slot="text-body"[^>]*>(.*?)</div>\s*</div>', t, re.S)
if not m:
    m = re.search(r'<div[^>]*id="[^"]*-post-rtjson-content"[^>]*>(.*?)</div>', t, re.S)
post['body'] = strip(m.group(1)) if m else None

# gallery order: look for i.redd.it / preview ids in gallery carousel
gal = []
for g in re.finditer(r'(?:i\.redd\.it|preview\.redd\.it)/([a-z0-9]{10,16})\.(jpg|png|gif|jpeg|webp)', t):
    if g.group(1) not in [x[0] for x in gal]:
        gal.append((g.group(1), g.group(2)))
post['image_ids_in_page_order'] = gal
# gallery captions?
caps = re.findall(r'<figcaption[^>]*>(.*?)</figcaption>', t, re.S)
post['figcaptions'] = [strip(c) for c in caps]

comments = []
for cm in re.finditer(r'<shreddit-comment\s[^>]*>', t):
    a = attrs(cm.group(0))
    start = cm.end()
    # body: first slot="comment" div after the tag
    b = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>\s*</div>', t[start:start + 200000], re.S)
    ts = re.search(r'<faceplate-timeago[^>]*ts="([^"]+)"', t[start:start + 20000])
    comments.append({
        'thingid': a.get('thingid'), 'author': a.get('author'), 'depth': a.get('depth'),
        'parentid': a.get('parentid'), 'score': a.get('score'), 'created': ts.group(1) if ts else None,
        'permalink': a.get('permalink'),
        'body': strip(b.group(1)) if b else None,
    })
json.dump({'post': post, 'comments': comments}, open(out, 'w'), indent=1, ensure_ascii=False)
print('comments', len(comments), 'images', len(gal))
