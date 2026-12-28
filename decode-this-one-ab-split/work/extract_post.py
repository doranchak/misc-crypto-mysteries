"""Extract post text + comments from the saved Reddit page (untrusted data; text only).
usage: python3 -I extract_post.py "<saved html>" <out_dir>"""
import re, html, json, sys
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
def txt(x):
    x = re.sub(r'<template.*?</template>', '', x, flags=re.S)
    x = re.sub(r'</p>', '\n', x); x = re.sub(r'<[^>]+>', '', x)
    return '\n'.join(l.strip() for l in html.unescape(x).splitlines() if l.strip())
post = re.search(r'<shreddit-post[^>]*>', s).group(0)
meta = {k: re.search(k + r'="([^"]*)"', post).group(1) for k in ('author', 'post-title', 'created-timestamp', 'permalink')}
body = txt(re.search(r'<div[^>]*slot="text-body"[^>]*>(.*?)</div>\s*</div>', s, re.S).group(1))
comments = []
tags = re.findall(r'<shreddit-comment[^>]*author="([^"]*)"[^>]*>', s)
bodies = [txt(m) for m in re.findall(r'<div[^>]*slot="comment"[^>]*>(.*?)</div>', s, re.S)]
for a, b in zip(tags, bodies): comments.append({'author': a, 'body': b})
json.dump({'meta': meta, 'body': body, 'comments': comments}, open(sys.argv[2] + '/post.json', 'w'), ensure_ascii=False, indent=1)
print(meta); print(body); print(comments)
