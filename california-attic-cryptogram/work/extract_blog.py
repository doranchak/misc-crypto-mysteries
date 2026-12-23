import sys, re, html
p = sys.argv[1]
t = open(p, encoding='utf-8', errors='replace').read()
i = t.find('class="content entry-content"')
j = t.find('<footer', i)
body = t[i:j] if j > 0 else t[i:i+60000]
# comments
ci = t.find('id="comments"')
imgs = re.findall(r'<img[^>]+src="([^"]+)"', body)
links = re.findall(r'<a[^>]+href="([^"]+)"', body)
def clean(s):
    s = re.sub(r'(?s)<script.*?</script>', '', s)
    s = re.sub(r'(?s)<style.*?</style>', '', s)
    s = re.sub(r'<br\s*/?>', '\n', s)
    s = re.sub(r'</p>|</li>|</h\d>|</div>', '\n', s)
    s = re.sub(r'<[^>]+>', '', s)
    s = html.unescape(s)
    s = re.sub(r'[ \t]+', ' ', s)
    s = re.sub(r'\n\s*\n+', '\n\n', s)
    return s.strip()
print(clean(body))
print('\nIMAGES:', imgs)
print('LINKS:', links)
