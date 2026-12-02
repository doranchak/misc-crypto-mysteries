"""Convert the zodiackillerciphers.com MediaWiki source of 'Crimo Cipher' to HTML for the report's reference section."""
import re, html

BOLD = re.compile(r"'{3}(.+?)'{3}")
ITAL = re.compile(r"'{2}(.+?)'{2}")


def _fix(url):
    url = url.replace('&amp;', '&')
    return re.sub(r'^http://(www\.)?zodiackillerciphers\.com', 'https://zodiackillerciphers.com', url)


def inline(t):
    t = html.escape(t, quote=False)
    t = BOLD.sub(r'<strong>\1</strong>', t)
    t = ITAL.sub(r'<em>\1</em>', t)
    links = []

    def keep(a):
        links.append(a)
        return '\x00%d\x00' % (len(links) - 1)

    t = re.sub(r'\[(https?://[^\s\]]+)\s+([^\]]+)\]',
               lambda m: keep('<a href="%s">%s</a>' % (html.escape(_fix(m.group(1))), m.group(2))), t)
    t = re.sub(r'\[(https?://[^\s\]]+)\]',
               lambda m: keep('<a href="%s">%s</a>' % (html.escape(_fix(m.group(1))), m.group(1))), t)
    t = re.sub(r'(https?://[^\s<\x00]+)',
               lambda m: keep('<a href="%s">%s</a>' % (html.escape(_fix(m.group(1))), m.group(1))), t)
    return re.sub(r'\x00(\d+)\x00', lambda m: links[int(m.group(1))], t)


def convert(src):
    out = []
    depth = 0

    def set_depth(d):
        nonlocal depth
        while depth < d:
            out.append('<ul>')
            depth += 1
        while depth > d:
            out.append('</ul>')
            depth -= 1

    for line in src.splitlines():
        s = line.rstrip()
        if not s.strip():
            set_depth(0)
            continue
        m = re.match(r'^(=+)\s*(.+?)\s*\1$', s)
        if m:
            set_depth(0)
            tag = 'h3' if len(m.group(1)) == 1 else 'h4'
            out.append('<%s class="wikih">%s</%s>' % (tag, inline(m.group(2)), tag))
            continue
        m = re.match(r'^(\*+)\s*(.*)$', s)
        if m:
            set_depth(len(m.group(1)))
            out.append('<li>%s</li>' % inline(m.group(2)))
            continue
        set_depth(0)
        out.append('<p>%s</p>' % inline(s.strip()))
    set_depth(0)
    return '\n'.join(out)


if __name__ == '__main__':
    h = convert(open('../source/wiki/crimo_cipher.wiki').read())
    print(len(h), 'links', h.count('<a href'), 'nested', len(re.findall(r'<a href="[^"]*<a', h)))
    print(h[:1200])
