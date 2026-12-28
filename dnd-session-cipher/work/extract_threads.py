"""Extract post + comments from browser-saved new-Reddit (shreddit) pages.
usage: python3.11 -I extract_threads.py <saved.html> <out.json>"""
import sys, json, re, html
from html.parser import HTMLParser

src, out = sys.argv[1], sys.argv[2]
t = open(src, encoding='utf-8', errors='replace').read()

def attrs_of(tag):
    return {k: html.unescape(v) for k, v in re.findall(r'([\w-]+)="([^"]*)"', tag)}

res = {'source_file': src.split('/')[-1]}
m = re.search(r'<shreddit-post\b[^>]*>', t)
if m:
    a = attrs_of(m.group(0))
    keep = ['id','post-title','author','created-timestamp','score','comment-count','content-href','permalink','post-type','subreddit-prefixed-name','domain','url']
    res['post_attrs'] = {k: a.get(k) for k in keep if k in a}
    res['post_attrs_all_keys'] = sorted(a)

def text_of(fragment):
    fragment = re.sub(r'<br\s*/?>', '\n', fragment)
    fragment = re.sub(r'</p>', '\n', fragment)
    s = re.sub(r'<[^>]+>', '', fragment)
    s = html.unescape(s)
    return re.sub(r'\n\s*\n+', '\n', s).strip()

# post body
pb = re.search(r'<div[^>]*(?:slot="text-body"|id="[^"]*-post-rtjson-content")[^>]*>(.*?)</div>\s*</div>', t, re.S)
res['post_body'] = text_of(pb.group(1)) if pb else None

comments = []
for m in re.finditer(r'<shreddit-comment\s[^>]*>', t):
    a = attrs_of(m.group(0))
    seg = t[m.end(): m.end()+60000]
    cm = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>', seg, re.S)
    body = text_of(cm.group(1)) if cm else None
    links = re.findall(r'href="([^"]+)"', cm.group(1)) if cm else []
    ts = re.search(r'<faceplate-timeago[^>]*ts="([^"]+)"', seg)
    comments.append({'author': a.get('author'), 'thingid': a.get('thingid'), 'parentid': a.get('parentid'),
                     'depth': a.get('depth'), 'score': a.get('score'), 'created': ts.group(1) if ts else a.get('created'),
                     'permalink': a.get('permalink'), 'body': body, 'links': links})
res['comments'] = comments
json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False)
print(src.split('/')[-1][:40], 'comments:', len(comments))
