"""Extract the post attributes and body text from the browser-saved Reddit page.
Usage: python3.11 -I work/extract_post.py '<saved page.html>' <out.json>"""
import re, sys, html, json
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
m = re.search(r'<shreddit-post\s([^>]*)>', s)
a = dict(re.findall(r'([\w-]+)="([^"]*)"', m.group(1)))
i = s.find('id="t3_1mk7uq8-post-rtjson-content"'); st = s.rfind('<div', 0, i)
j = s.find('</shreddit-post-text-body>', st)
b = s[st:j]
b = re.sub(r'<figure.*?</figure>', '\n[image: inherited-cipher-v0-rgk95six3nhf1.png, 84x90]\n', b, flags=re.S)
b = re.sub(r'</p>|<br\s*/?>|</pre>', '\n', b); b = re.sub(r'<[^>]+>', '', b)
b = '\n'.join(l.strip() for l in html.unescape(b).split('\n') if l.strip())
out = {k: a.get(k) for k in ('id', 'post-title', 'author', 'created-timestamp', 'permalink', 'score', 'comment-count', 'post-type')}
out['body'] = b
json.dump(out, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
print(b)
