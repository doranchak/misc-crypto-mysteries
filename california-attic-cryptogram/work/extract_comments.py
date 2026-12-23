import sys, re, html, json
t = open(sys.argv[1], encoding='utf-8', errors='replace').read()
out = []
for m in re.finditer(r'<div id="comment-(\d+)" class="comment[^"]*depth-(\d+)[^"]*">(.*?)<!--/comment-->', t, re.S):
    cid, depth, blk = m.groups()
    a = re.search(r'<span class="fn">(.*?)</span>', blk, re.S)
    hdr = re.search(r'<div class="header">(.*?)</div>\s*<div class="content">', blk, re.S)
    b = re.search(r'<div class="content">(.*?)</div>\s*$', blk, re.S)
    def clean(s):
        s = re.sub(r'<br\s*/?>', '\n', s); s = re.sub(r'</p>', '\n', s)
        s = re.sub(r'<[^>]+>', '', s); s = html.unescape(s)
        return re.sub(r'\n\s*\n+', '\n', s).strip()
    h = clean(hdr.group(1)) if hdr else ''
    date = re.search(r'\d+\. \w+ \d{4}', h)
    out.append({'id': cid, 'depth': int(depth), 'author': clean(a.group(1)) if a else None, 'header': ' '.join(h.split()), 'date': date.group(0) if date else None, 'body': clean(b.group(1)) if b else None})
json.dump(out, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
for c in out:
    print('#', c['id'], 'd', c['depth'], '|', c['author'], '|', c['header']); print(c['body']); print()
