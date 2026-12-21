"""Parse comments from an old-reddit (old.reddit-style) HTML snapshot.
Usage: python3.11 -I parse_oldreddit.py <html files>. Spoilers rendered as >!...!<."""
import sys, re, html
def clean(md):
    md = re.sub(r'<span class="md-spoiler-text"[^>]*>(.*?)</span>', r'>!\1!<', md, flags=re.S)
    md = re.sub(r'<br\s*/?>', '\n', md)
    md = re.sub(r'</p>', '\n', md)
    md = re.sub(r'<a [^>]*href="([^"]*)"[^>]*>(.*?)</a>', r'\2 [\1]', md, flags=re.S)
    md = re.sub(r'<[^>]+>', '', md)
    return html.unescape(md).strip()
for fn in sys.argv[1:]:
    t = open(fn, encoding='utf-8', errors='replace').read()
    parts = re.split(r'(?=<div class=" thing id-t1_)', t)
    print('=====', fn, len(parts) - 1, 'comments')
    for p in parts[1:]:
        cid = re.search(r'data-fullname="(t1_\w+)"', p).group(1)
        au = re.search(r'data-author="([^"]*)"', p)
        tm = re.search(r'<time[^>]*datetime="([^"]+)"', p)
        md = re.search(r'<div class="usertext-body[^"]*"[^>]*><div class="md">(.*?)</div>\s*</div>', p, re.S)
        print('--', cid, au.group(1) if au else '?', tm.group(1) if tm else '?')
        print(clean(md.group(1)) if md else '[no body]')
