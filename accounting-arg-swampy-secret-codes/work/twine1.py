"""Minimal parser for Twine 1.x (Sugarcane) published HTML: returns story passages from #storeArea."""
import html, re

def load(path):
    s = open(path, encoding='utf-8-sig', errors='replace').read()
    build = re.search(r'Made in (Twine [^\n]*)\nBuilt on ([^\n]*)', s)
    i = s.find('id="storeArea"')
    out = []
    for idx, (name, attrs, body) in enumerate(re.findall(r'<div tiddler="([^"]*)"([^>]*)>(.*?)</div>', s[i:], re.S)):
        g = lambda k: (re.search(k + r'="([^"]*)"', attrs) or [None, ''])[1]
        tags = g('tags')
        text = html.unescape(body)
        if 'Twine.image' in tags:
            text = '[image data, %d bytes]' % len(text)
        else:
            text = text.replace('\\n', '\n').replace('\\t', '\t')
        out.append(dict(index=idx, name=html.unescape(name), tags=tags, created=g('created'),
                        position=g('twine-position'), text=text))
    return dict(made_in=build.group(1) if build else None, built_on=build.group(2) if build else None,
                passages=out)
