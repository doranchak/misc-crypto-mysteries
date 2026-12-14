import re, html, sys
src, dst = sys.argv[1], sys.argv[2]
s = open(src, encoding='utf-8', errors='replace').read()
s = re.sub(r'<(script|style|noscript)\b.*?</\1>', '', s, flags=re.S|re.I)
s = re.sub(r'<img[^>]*?src="([^"]*)"[^>]*>', r'[IMG \1]', s)
s = re.sub(r'<a [^>]*?href="([^"]*)"[^>]*>', r'[A \1]', s)
s = re.sub(r'<br ?/?>|</p>|</h\d>|</li>|</pre>|</tr>|</div>', '\n', s, flags=re.I)
s = re.sub(r'<[^>]+>', '', s)
s = html.unescape(s)
s = re.sub(r'[ \t]+', ' ', s)
s = re.sub(r'\n\s*\n+', '\n\n', s)
open(dst, 'w').write(s)
print(dst, len(s))
