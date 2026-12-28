"""Extract post metadata and body text from the browser-saved thread page."""
import sys, re, html, json
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
m = re.search(r'<shreddit-post ([^>]*)>', s)
a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
b = re.search(r'slot="text-body"[^>]*>(.*?)</div>\s*</div>', s, re.S)
body = re.sub(r'</p>', '\n', b.group(1)); body = html.unescape(re.sub(r'<[^>]+>', '', body))
body = re.sub(r'[ \t]+', ' ', body); body = re.sub(r'\n\s*\n+', '\n', body).strip()
out = {k: a.get(k) for k in ('id', 'post-title', 'author', 'created-timestamp', 'score', 'comment-count', 'permalink', 'post-type')}
out['body'] = body
out['note'] = 'extracted from the browser-saved page (user download, 2026-12-25); image = glyph-line-encoding-v0-gsnla6zgo4h11.webp'
json.dump(out, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
