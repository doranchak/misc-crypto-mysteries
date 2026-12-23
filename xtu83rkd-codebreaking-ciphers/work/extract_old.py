import sys, re, html
from html.parser import HTMLParser
p = sys.argv[1]
s = open(p, encoding='utf-8', errors='replace').read()
# title
m = re.search(r'<title>(.*?)</title>', s, re.S); print("TITLE:", html.unescape(m.group(1)) if m else None)
# post link url
for m in re.finditer(r'<a class="title[^"]*" [^>]*href="([^"]+)"', s): print("LINK:", m.group(1))
for m in re.finditer(r'data-url="([^"]+)"', s): print("DATA-URL:", m.group(1))
for m in re.finditer(r'<time title="([^"]+)" datetime="([^"]+)"', s): print("TIME:", m.group(2)); break
# selftext / comments: usertext-body md
class T(HTMLParser):
    def __init__(s): super().__init__(); s.out=[]; s.depth=0; s.cur=None
for m in re.finditer(r'data-author="([^"]*)"', s): pass
# split by "entry" blocks
blocks = re.split(r'(?=<div class=" thing id-t[13]_)', s)
for b in blocks[1:]:
    tid = re.match(r'<div class=" thing id-(t[13]_\w+)', b).group(1)
    au = re.search(r'data-author="([^"]*)"', b)
    tm = re.search(r'datetime="([^"]+)"', b)
    md = re.search(r'<div class="md">(.*?)</div>', b, re.S)
    txt = ''
    if md:
        txt = re.sub(r'<br\s*/?>', '\n', md.group(1))
        txt = re.sub(r'</p>', '\n', txt)
        txt = html.unescape(re.sub(r'<[^>]+>', '', txt)).strip()
    print(f"--- {tid} u/{au.group(1) if au else '?'} {tm.group(1) if tm else ''}\n{txt}\n")
