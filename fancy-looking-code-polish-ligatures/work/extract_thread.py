# Extract post + comments (author, date, score, parent, body, images) from the browser-saved shreddit page.
import sys, re, json, html
src = sys.argv[1]; out = sys.argv[2]
t = open(src, encoding='utf-8', errors='replace').read()
m = re.search(r'<shreddit-post\b([^>]*)>', t)
attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
post = {k: html.unescape(attrs.get(k, '')) for k in ['id', 'author', 'post-title', 'created-timestamp', 'score', 'comment-count', 'content-href', 'permalink', 'post-type']}
def strip(s):
    s = re.sub(r'<br\s*/?>', '\n', s); s = re.sub(r'</p>', '\n', s)
    s = re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>', lambda mm: mm.group(2) if mm.group(2).strip() == html.unescape(mm.group(1)).strip() else f'{mm.group(2)} <{mm.group(1)}>', s, flags=re.S)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    return '\n'.join(l.strip() for l in s.split('\n') if l.strip())
mb = re.search(r'<div[^>]*(?:slot="text-body"|id="[^"]*-post-rtjson-content")[^>]*>(.*?)</div>', t, re.S)
post['body'] = strip(mb.group(1)) if mb else ''
starts = [mm for mm in re.finditer(r'<shreddit-comment\s[^>]*author="[^"]*"[^>]*>', t)]
comments = []
for i, cm in enumerate(starts):
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', cm.group(0)))
    seg = t[cm.end(): starts[i + 1].start() if i + 1 < len(starts) else len(t)]
    bm = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>', seg, re.S)
    body = strip(bm.group(1)) if bm else ''
    imgs = sorted(set(re.findall(r'https://preview\.redd\.it/(fancy-looking-code-v0-[a-z0-9]+\.\w+)', seg)))
    comments.append({'author': a.get('author'), 'id': a.get('thingid'), 'parent': a.get('parentid'), 'depth': int(a.get('depth', 0)),
                     'score': a.get('score'), 'created': a.get('created'), 'permalink': 'https://www.reddit.com' + html.unescape(a.get('permalink', '')),
                     'body': body, 'images': imgs})
json.dump({'source': 'browser-saved page "Fancy looking code _ r_codes.html" (sort=NEW), saved 2026-12-25', 'post': post, 'comments': comments}, open(out, 'w'), indent=1, ensure_ascii=False)
print(post['author'], post['created-timestamp'], post['score'], post['comment-count'])
for c in comments:
    print('---', c['depth'], c['author'], c['score'], c['created'][:10], c['id'], c['parent'], c['images'])
    print('   ', c['body'][:300].replace('\n', ' | '))
