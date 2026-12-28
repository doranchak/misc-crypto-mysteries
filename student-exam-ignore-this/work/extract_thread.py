import sys, json
import lxml.html
p = sys.argv[1]
doc = lxml.html.document_fromstring(open(p, 'rb').read().decode('utf-8', 'replace'))
out = {}
posts = doc.xpath('//shreddit-post')
if posts:
    post = posts[0]
    out['post'] = {k: post.get(k) for k in ['author','post-title','created-timestamp','permalink','id','score','comment-count','content-href']}
    body = post.xpath('.//*[@slot="text-body"]')
    out['post']['body'] = body[0].text_content().strip() if body else None
cs = []
for c in doc.xpath('//shreddit-comment'):
    txt = c.xpath('.//*[@slot="comment"]')
    t = '\n'.join(x.strip() for x in txt[0].itertext() if x.strip()) if txt else None
    cs.append({'author': c.get('author'), 'depth': c.get('depth'), 'thingid': c.get('thingid'), 'parentid': c.get('parentid'), 'score': c.get('score'), 'created': c.get('created'), 'text': t})
out['comments'] = cs
json.dump(out, open(sys.argv[2],'w'), indent=1, ensure_ascii=False)
print(json.dumps(out.get('post'), indent=1, ensure_ascii=False))
for c in cs:
    print('  '*int(c['depth'] or 0), f"[{c['author']}] ({c['score']}):", (c['text'] or '')[:600].replace('\n',' / '))
