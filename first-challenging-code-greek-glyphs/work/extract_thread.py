"""Extract the post and its comments from the browser-saved new-Reddit page (untrusted data; text only).
Usage: python3.11 -I extract_thread.py SAVED.html OUT.json"""
import sys, re, json, html
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
def attrs(tag):
    return {k: html.unescape(v) for k, v in re.findall(r'([\w-]+)="([^"]*)"', tag)}
def text_of(div_id):
    m = re.search(r'<div[^>]*id="' + re.escape(div_id) + r'"[^>]*>', s)
    if not m: return ''
    i = m.end(); depth = 1
    for t in re.finditer(r'<(/?)div\b[^>]*>', s[i:]):
        depth += -1 if t.group(1) else 1
        if depth == 0:
            inner = s[i:i + t.start()]; break
    inner = re.sub(r'<br\s*/?>', '\n', inner)
    inner = re.sub(r'</p>', '\n\n', inner)
    inner = re.sub(r'<[^>]+>', '', inner)
    t = '\n'.join(l.strip() for l in html.unescape(inner).split('\n'))
    return re.sub(r'\n\n+', '\n\n', t).strip()
p = attrs(re.search(r'<shreddit-post\b[^>]*>', s).group(0))
post = {k: p.get(k) for k in ['id', 'author', 'post-title', 'created-timestamp', 'score', 'comment-count', 'content-href', 'permalink']}
post['body'] = text_of(post['id'] + '-post-rtjson-content')
comments = []
for m in re.finditer(r'<shreddit-comment\b[^>]*>', s):
    a = attrs(m.group(0))
    if 'thingid' not in a: continue
    comments.append({'id': a['thingid'], 'author': a.get('author'), 'is_op': 'is-op' in a, 'created': a.get('created'),
                     'score': a.get('score'), 'depth': a.get('depth'), 'parent': a.get('parentid'),
                     'permalink': 'https://www.reddit.com' + a.get('permalink', ''), 'body': text_of(a['thingid'] + '-comment-rtjson-content')})
json.dump({'source': 'browser-saved copy of https://www.reddit.com' + post['permalink'], 'post': post, 'comments': comments},
          open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(len(comments), 'comments')
