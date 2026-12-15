# Convert WP REST JSON (list with content.rendered) to plain text; usage: wp2txt.py file.json
import json,sys,re,html
for f in sys.argv[1:]:
    d=json.load(open(f))
    for p in d:
        t=p['content']['rendered']
        t=re.sub(r'<a [^>]*href="([^"]+)"[^>]*>(.*?)</a>',r'\2 [\1]',t,flags=re.S)
        t=re.sub(r'<img [^>]*src="([^"]+)"[^>]*>',r'[IMG \1]',t)
        t=re.sub(r'<br ?/?>|</p>|</li>|</h\d>','\n',t)
        t=re.sub(r'<[^>]+>','',t)
        print('=====',p['date'],p['link']); print(html.unescape(t).strip())
