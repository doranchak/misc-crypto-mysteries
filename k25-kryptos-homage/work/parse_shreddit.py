"""Extract comments from a new-Reddit (shreddit) Wayback capture into JSON."""
import re, html, json, sys
src, out = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8', errors='replace').read()
def attr(tag, name):
    m = re.search(r'\b' + name + r'="([^"]*)"', tag)
    return html.unescape(m.group(1)) if m else None
comments = []
for m in re.finditer(r'<shreddit-comment\b(?!-)[^>]*>', s, re.S):
    tag = m.group(0)
    tid = attr(tag, 'thingId')
    c = {'id': tid, 'author': attr(tag, 'author'), 'depth': attr(tag, 'depth'),
         'score': attr(tag, 'score'), 'parentId': attr(tag, 'parentId'),
         'permalink': attr(tag, 'permalink')}
    # body
    rest = s[m.end():]
    k = rest.find('id="' + tid + '-comment-rtjson-content"')
    if k >= 0:
        seg = rest[k:]
        e = min([x for x in (seg.find('<shreddit-comment-action-row'), seg.find('<shreddit-comment '), seg.find('slot="actionRow"')) if x > 0] or [len(seg)])
        body = seg[seg.find('>')+1:e]
        body = re.sub(r'<br\s*/?>', '\n', body)
        body = re.sub(r'</p>\s*<p[^>]*>', '\n\n', body)
        body = re.sub(r'<[^>]+>', '', body)
        body = html.unescape(body)
        body = re.sub(r'[ \t]+', ' ', body)
        body = re.sub(r'\n\s*\n\s*', '\n\n', body)
        c['body'] = '\n'.join(l.strip() for l in body.strip().split('\n'))
    # time
    tm = re.search(r'<faceplate-timeago[^>]*ts="([^"]*)"', s[m.end():m.end()+6000])
    c['created'] = tm.group(1) if tm else None
    comments.append(c)
json.dump(comments, open(out, 'w'), indent=1, ensure_ascii=False)
print(len(comments), 'comments;', sum(1 for c in comments if c.get('body')), 'with body')
