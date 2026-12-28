"""Extract post + comments from the browser-saved shreddit HTML page.
Usage: python3.11 -I extract_thread.py <saved.html> <out.json>
"""
import sys, json, re, html
from html.parser import HTMLParser

src, out = sys.argv[1], sys.argv[2]
doc = open(src, encoding='utf-8', errors='replace').read()

def attrs_of(tag):
    return {m.group(1): html.unescape(m.group(3) if m.group(3) is not None else '')
            for m in re.finditer(r'([\w:-]+)(=("([^"]*)"|\S+))?', tag)} if False else \
        {k: html.unescape(v) for k, v in re.findall(r'([\w:-]+)="([^"]*)"', tag)}

def strip(s):
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'</p>', '\n\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    return re.sub(r'\n{3,}', '\n\n', s).strip()

m = re.search(r'<shreddit-post\s[^>]*>', doc)
post = attrs_of(m.group(0))
keep = ['id', 'author', 'post-title', 'created-timestamp', 'score', 'comment-count', 'content-href', 'permalink', 'post-type']
res = {'post': {k: post.get(k) for k in keep}}
bm = re.search(r'<div[^>]*(slot="text-body"|id="t3_[^"]*-post-rtjson-content")[^>]*>(.*?)</div>', doc, re.S)
res['post']['body'] = strip(bm.group(2)) if bm else ''

comments = []
for cm in re.finditer(r'<shreddit-comment\s[^>]*>', doc):
    a = attrs_of(cm.group(0))
    start = cm.end()
    # body: first slot="comment" div after the tag
    bm = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>\s*</div>', doc[start:start + 200000], re.S)
    body = strip(bm.group(1)) if bm else ''
    tm = re.search(r'<time[^>]*datetime="([^"]+)"', doc[start:start + 20000])
    comments.append({'thingid': a.get('thingid'), 'author': a.get('author'), 'depth': a.get('depth'),
                     'parentid': a.get('parentid'), 'score': a.get('score'),
                     'created': tm.group(1) if tm else a.get('created'), 'body': body})
res['comments'] = comments
json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False)
print(len(comments), 'comments')
