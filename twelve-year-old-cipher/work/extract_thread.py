import sys, json
import lxml.html
p = sys.argv[1]
doc = lxml.html.fromstring(open(p, 'rb').read())
def txt(el):
    if el is None: return ''
    parts = []
    for b in el.iter():
        pass
    return '\n'.join(s.strip() for s in el.itertext() if s.strip())
out = {}
posts = doc.xpath('//shreddit-post')
if posts:
    post = posts[0]
    out['post_attrs'] = {k: post.get(k) for k in ['author','post-title','created-timestamp','id','permalink','score','comment-count']}
    body = post.xpath('.//*[@slot="text-body"]')
    out['post_text'] = txt(body[0]) if body else None
comments = []
for c in doc.xpath('//shreddit-comment'):
    d = {k: c.get(k) for k in ['author','thingid','parentid','depth','created','score']}
    t = c.xpath('.//*[@id="' + c.get("thingid") + '-comment-rtjson-content"]')
    d['text'] = txt(t[0]) if t else ''
    comments.append(d)
out['comments'] = comments
json.dump(out, open(sys.argv[2],'w'), indent=1, ensure_ascii=False)
print(json.dumps(out.get('post_attrs'), indent=1)); print(out.get('post_text'))
for d in comments:
    print('---', d['depth'], d['author'], d['created'], d['score'], d['thingid'], d['parentid']); print(d['text'])
