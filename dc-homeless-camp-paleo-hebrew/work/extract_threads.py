"""Extract post text and comments from the saved Reddit HTML pages (lxml)."""
import sys, json
import lxml.html

def text_of(el):
    if el is None: return ''
    parts = []
    for p in el.iter():
        if p.tag in ('p', 'li', 'pre', 'blockquote', 'h1', 'h2', 'h3'):
            t = p.text_content().strip()
            if t and p.tag != 'blockquote': parts.append(t)
    if not parts:
        return el.text_content().strip()
    # dedupe nested li/p
    res = []
    for t in parts:
        if not res or t != res[-1]: res.append(t)
    return '\n'.join(res)

out = {}
for path in sys.argv[1:-1]:
    doc = lxml.html.parse(path).getroot()
    info = {}
    posts = doc.xpath('//shreddit-post')
    if posts:
        p = posts[0]
        for k in ('author', 'post-title', 'created-timestamp', 'permalink', 'score', 'content-href'):
            info[k] = p.get(k)
        body = p.xpath('.//*[@slot="text-body"]')
        info['body'] = text_of(body[0]) if body else ''
    comments = []
    for c in doc.xpath('//shreddit-comment'):
        content = [e for e in c.xpath(".//*[@slot='comment']") if next(e.iterancestors("shreddit-comment")) is c]
        content = content[0] if content else None
        imgs = [i.get('src') for i in content.iter('img')] if content is not None else []
        links = [a.get('href') for a in content.iter('a')] if content is not None else []
        comments.append({'id': c.get('thingid'), 'author': c.get('author'), 'parent': c.get('parentid'),
                         'depth': c.get('depth'), 'score': c.get('score'), 'created': c.get('created'),
                         'text': text_of(content), 'imgs': imgs, 'links': links})
    info['comments'] = comments
    out[path.split('/')[-1]] = info
json.dump(out, open(sys.argv[-1], 'w'), indent=1, ensure_ascii=False)
for k, v in out.items():
    print('=====', k)
    print('POST', v.get('author'), v.get('created-timestamp'), v.get('post-title'), v.get('content-href'))
    print(v.get('body'))
    for c in v['comments']:
        print('--', c['depth'], c['author'], c['score'], c['created'], c['id'], c['parent'])
        print('  ', c['text'].replace('\n', ' | ')[:900])
        if c['imgs']: print('   IMGS', c['imgs'])
        if c['links']: print('   LINKS', c['links'])
