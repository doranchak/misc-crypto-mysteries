import sys, re, html
from html.parser import HTMLParser
src = open(sys.argv[1], encoding='utf-8', errors='replace').read()
# split into posts
posts = re.split(r'<div id="p\d+" class="post', src)
ids = re.findall(r'<div id="p(\d+)" class="post', src)
for pid, p in zip(ids, posts[1:]):
    author = re.search(r'<p class="author">.*?viewprofile[^"]*"[^>]*>([^<]+)</a>', p, re.S)
    when = re.search(r'</strong> &raquo; ([^<]+)<', p) or re.search(r'&raquo; </span>([^<]+)<', p)
    subj = re.search(r'<h3[^>]*><a[^>]*>([^<]*)</a>', p)
    body = re.search(r'<div class="content">(.*?)</div>\s*(?:<div id="sig|<div class="notice|<dl class="attachbox|\s*</div>\s*<dl class="postprofile|</div>)', p, re.S)
    b = body.group(1) if body else ''
    b = re.sub(r'<br\s*/?>', '\n', b)
    b = re.sub(r'<img[^>]*src="([^"]+)"[^>]*>', r'[img \1]', b)
    b = re.sub(r'<a[^>]*href="([^"]+)"[^>]*>(.*?)</a>', r'\2 <\1>', b)
    b = re.sub(r'<blockquote[^>]*><div><cite>(.*?)</cite>', r'[quote \1]', b)
    b = re.sub(r'</blockquote>', '[/quote]', b)
    b = re.sub(r'<[^>]+>', '', b)
    b = html.unescape(b)
    print('='*70)
    print('post', pid, '|', author.group(1) if author else '?', '|', (when.group(1).strip() if when else '?'), '|', subj.group(1) if subj else '')
    print(b.strip())
