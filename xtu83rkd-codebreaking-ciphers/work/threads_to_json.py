# Extract post + comments from old-Reddit Wayback captures into one JSON file (no HTML kept).
import sys, re, html, json, os
sys.path.insert(0, os.path.dirname(__file__))
from extract_new import extract as extract_new
src_old, src_new, out = sys.argv[1], sys.argv[2], sys.argv[3]
caps = {}
for line in open(sys.argv[4]):  # old CDX list: url ts
    p = line.split()
    if len(p) >= 2:
        m = re.search(r'/comments/([a-z0-9]+)/', p[0])
        if m: caps.setdefault(m.group(1), (p[0], p[1]))
res = []
for fn in sorted(os.listdir(src_old)):
    pid = fn[:-5]
    s = open(os.path.join(src_old, fn), encoding='utf-8', errors='replace').read()
    title = re.search(r'<title>(.*?)</title>', s, re.S)
    link = re.search(r'data-url="([^"]+)"', s)
    items = []
    for b in re.split(r'(?=<div class=" thing id-t[13]_)', s)[1:]:
        tid = re.match(r'<div class=" thing id-(t[13]_\w+)', b).group(1)
        au = re.search(r'data-author="([^"]*)"', b)
        tm = re.search(r'datetime="([^"]+)"', b)
        par = re.search(r'data-parent="?([^" >]*)', b)
        md = re.search(r'<div class="md">(.*?)</div>', b, re.S)
        txt = ''
        if md:
            t = re.sub(r'<br\s*/?>', '\n', md.group(1)); t = re.sub(r'</p>', '\n', t)
            txt = html.unescape(re.sub(r'<[^>]+>', '', t)).strip()
        items.append(dict(id=tid, author=au.group(1) if au else None, time=tm.group(1) if tm else None, text=txt))
    url, ts = caps.get(pid, (None, None))
    newd = {}
    nf = os.path.join(src_new, pid + '.html')
    if os.path.exists(nf):
        newd = extract_new(open(nf, encoding='utf-8', errors='replace').read())
    res.append(dict(id=pid, title=html.unescape(title.group(1)).rsplit(' : ', 1)[0] if title else None,
                    link=link.group(1) if link else None, wayback=f"https://web.archive.org/web/{ts}/{url}" if url else None,
                    post_title_new=newd.get('post-title'), created=newd.get('created-timestamp'), score=newd.get('score'),
                    items=items))
json.dump(res, open(out, 'w'), ensure_ascii=False, indent=1)
print(len(res), 'threads')
