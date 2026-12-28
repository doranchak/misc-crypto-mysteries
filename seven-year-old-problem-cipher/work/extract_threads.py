"""Extract post text and comments from browser-saved shreddit pages."""
import sys, re, json, html
from html.parser import HTMLParser

def strip_tags(s):
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'</p>\s*', '\n\n', s)
    s = re.sub(r'</li>', '\n', s)
    s = re.sub(r'<li[^>]*>', '- ', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t]+\n', '\n', s)
    s = re.sub(r'\n{3,}', '\n\n', s)
    return s.strip()

def attrs(tag):
    return {m.group(1): html.unescape(m.group(2)) for m in re.finditer(r'([\w:-]+)="([^"]*)"', tag)}

def extract(path):
    doc = open(path, encoding='utf-8', errors='replace').read()
    out = {}
    m = re.search(r'<shreddit-post[^>]*>', doc)
    a = attrs(m.group(0))
    out['post'] = {k: a.get(k) for k in ['id', 'permalink', 'content-href', 'post-title', 'author', 'created-timestamp', 'score', 'comment-count', 'post-type', 'domain', 'subreddit-prefixed-name', 'content-href']}
    # post body
    bodies = []
    for mm in re.finditer(r'<div[^>]*(?:slot="text-body"|id="[^"]*-post-rtjson-content")[^>]*>(.*?)</div>\s*(?:</div>)?', doc, re.S):
        bodies.append(mm.group(1))
    # more robust: find id="t3_...-post-rtjson-content" and take up to matching close
    pb = []
    for mm in re.finditer(r'id="(t3_\w+)-post-rtjson-content"', doc):
        start = mm.start()
        # find enclosing div start
        s = doc.rfind('<div', 0, start)
        # naive depth matcher
        i = s; depth = 0
        for t in re.finditer(r'<(/?)div\b[^>]*>', doc[s:]):
            if t.group(1): depth -= 1
            else: depth += 1
            if depth == 0:
                pb.append((mm.group(1), doc[s:s + t.end()]))
                break
    out['post_body_html'] = [b for _, b in pb]
    out['post_body_text'] = [strip_tags(b) for _, b in pb]
    # links inside post
    out['post_links'] = sorted(set(re.findall(r'href="([^"]+)"', ''.join(b for _, b in pb))))
    # comments
    comments = []
    for mm in re.finditer(r'<shreddit-comment\s[^>]*>', doc):
        ca = attrs(mm.group(0))
        tid = ca.get('thingid')
        # find comment body: div with id="<thingid>-comment-rtjson-content" or slot="comment"
        body = ''
        bm = re.search(r'id="%s-comment-rtjson-content"' % re.escape(tid or 'xx'), doc)
        if bm:
            s = doc.rfind('<div', 0, bm.start())
            depth = 0
            for t in re.finditer(r'<(/?)div\b[^>]*>', doc[s:]):
                if t.group(1): depth -= 1
                else: depth += 1
                if depth == 0:
                    body = doc[s:s + t.end()]; break
        ts = None
        tm = re.search(r'<faceplate-timeago[^>]*ts="([^"]+)"', doc[mm.end():mm.end() + 20000])
        if tm: ts = tm.group(1)
        comments.append({'id': tid, 'author': ca.get('author'), 'depth': ca.get('depth'), 'parent': ca.get('parentid'),
                         'score': ca.get('score'), 'permalink': ca.get('permalink'), 'created': ts,
                         'body': strip_tags(body), 'links': sorted(set(re.findall(r'href="([^"]+)"', body)))})
    out['comments'] = comments
    return out

if __name__ == '__main__':
    res = {}
    for p in sys.argv[1:-1]:
        res[p.rsplit('/', 1)[-1]] = extract(p)
    json.dump(res, open(sys.argv[-1], 'w'), indent=1, ensure_ascii=False)
    for k, v in res.items():
        print('==', k)
        print(json.dumps(v['post'], ensure_ascii=False))
        print('BODY:', v['post_body_text'])
        print('LINKS:', v['post_links'])
        print('ncomments', len(v['comments']))
