# Extract title/author/time/body/images/comment count from a new-Reddit (shreddit) Wayback capture.
import sys, re, html, json
def extract(s):
    d = {}
    m = re.search(r'<shreddit-post([^>]*)>', s)
    attrs = m.group(1) if m else ''
    for k in ['author', 'created-timestamp', 'comment-count', 'post-title', 'content-href', 'post-type', 'score', 'permalink', 'id']:
        mm = re.search(r'\s' + k + r'="([^"]*)"', attrs)
        d[k] = html.unescape(mm.group(1)) if mm else None
    mm = re.search(r'<div[^>]*slot="text-body"[^>]*>(.*?)</div>\s*</div>', s, re.S)
    if mm:
        t = re.sub(r'<br\s*/?>', '\n', mm.group(1)); t = re.sub(r'</p>', '\n', t)
        d['body'] = html.unescape(re.sub(r'<[^>]+>', '', t)).strip()
    d['images'] = sorted(set(re.findall(r'i\.redd\.it/[a-z0-9]+\.(?:jpg|png|gif|jpeg)', s)))
    d['imgur'] = sorted(set(re.findall(r'i\.imgur\.com/[A-Za-z0-9]+\.\w+', s)))
    return d
if __name__ == '__main__':
    for p in sys.argv[1:]:
        s = open(p, encoding='utf-8', errors='replace').read()
        print(p.split('/')[-1], json.dumps(extract(s), ensure_ascii=False))
