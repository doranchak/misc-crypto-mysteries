"""Extract post + comments from the browser-saved shreddit page into src/reddit/thread.json.
Usage: python3.11 -I extract_thread.py <saved.html> <out.json>
"""
import sys, re, json, html as H

src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8', errors='replace').read()

def attrs(tag):
    return {k: H.unescape(v) for k, v in re.findall(r'([\w:-]+)="([^"]*)"', tag)}

def text_of(fragment):
    frag = re.sub(r'<br\s*/?>', '\n', fragment)
    frag = re.sub(r'</p>|</li>|</h\d>|</pre>|</blockquote>', '\n', frag)
    # keep link targets
    frag = re.sub(r'<a [^>]*href="([^"]*)"[^>]*>(.*?)</a>', lambda m: f"{m.group(2)} [{H.unescape(m.group(1))}]", frag, flags=re.S)
    frag = re.sub(r'<[^>]+>', '', frag)
    frag = H.unescape(frag)
    lines = [l.strip() for l in frag.split('\n')]
    t = '\n'.join(lines)
    return re.sub(r'\n{3,}', '\n\n', t).strip()

res = {}
m = re.search(r'<shreddit-post[^>]*>', s)
pa = attrs(m.group(0))
res['post'] = {k: pa.get(k) for k in ['id', 'post-title', 'author', 'created-timestamp', 'score', 'comment-count', 'permalink', 'post-type', 'content-href']}
# post body
mb = re.search(r'<div[^>]*slot="text-body"[^>]*>(.*?)</shreddit-post-text-body>', s, re.S) or \
     re.search(r'id="t3_ov3rkr-post-rtjson-content"[^>]*>(.*?)</div>\s*</div>', s, re.S)
res['post']['body'] = text_of(mb.group(1)) if mb else None
# images in post
res['post']['images'] = sorted(set(re.findall(r'https://(?:i|preview)\.redd\.it/[^"\s?&]+', s[m.start():m.start()+200000])))

comments = []
for cm in re.finditer(r'<shreddit-comment\s[^>]*>', s):
    a = attrs(cm.group(0))
    start = cm.end()
    # find the slot="comment" div after this tag
    mm = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>\s*(?:</div>\s*)?(?=<|$)', s[start:start+300000], re.S)
    body = None
    if mm:
        # take content until the closing of the md block
        seg = s[start + mm.start(): start + mm.start() + 100000]
        md = re.search(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>\s*<', seg, re.S)
        body = text_of(md.group(1)) if md else text_of(mm.group(1))
    ts = re.search(r'<faceplate-timeago[^>]*ts="([^"]+)"', s[start:start+20000])
    comments.append({
        'thingid': a.get('thingid'), 'author': a.get('author'), 'depth': a.get('depth'),
        'parentid': a.get('parentid'), 'score': a.get('score'), 'created': ts.group(1) if ts else None,
        'body': body,
    })
res['comments'] = comments
json.dump(res, open(out, 'w'), indent=1, ensure_ascii=False)
print(json.dumps(res['post'], indent=1, ensure_ascii=False)[:3000])
for c in comments:
    print('---', c['author'], c['depth'], c['thingid'], c['parentid'], c['score'], c['created'])
    print((c['body'] or '')[:1500])
