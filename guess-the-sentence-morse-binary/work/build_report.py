#!/usr/bin/env python3
"""Fill work/template.html with the static transcription and key tables -> index.html.

Usage (from the folder): python3 -I work/build_report.py work/template.html results/archive/post.json index.html
"""
import json, sys, html

DIG = {'-----': '0', '.----': '1'}
LET = {'.': 'E', '...': 'S', '.-.': 'R', '---': 'O', '--': 'M'}


def esc(s):
    return html.escape(s, quote=True)


def morse_span(code):
    return ''.join('<i class="dot"></i>' if c == '.' else '<i class="dash"></i>' for c in code)


def main():
    tpl, src, out = sys.argv[1:4]
    rec = json.load(open(src))['data'][0]
    body, title = rec['selftext'], rec['title']
    groups = body.split('     ')
    rows, chars = [], []
    for i, g in enumerate(groups, 1):
        codes = g.split(' ')
        bits = ''.join(DIG[c] for c in codes)
        v = int(bits, 2)
        ch = chr(v)
        chars.append((ch, bits, codes))
        shown = '␣ (space)' if ch == ' ' else esc(ch)
        rows.append(
            f'<tr data-i="{i-1}"><td class="c">{i}</td><td class="mono mm">{esc(" ".join(codes))}</td>'
            f'<td class="mono">{bits[:4]}&#8239;{bits[4:]}</td><td class="c mono">{v}</td>'
            f'<td class="c mono">{v:02X}</td><td class="c big">{shown}</td></tr>')
    plain = ''.join(c for c, _, _ in chars)

    # letter -> bits -> morse key (every distinct character in the message)
    seen = {}
    for c, b, codes in chars:
        seen.setdefault(c, [b, codes, 0])
        seen[c][2] += 1
    keyrows = []
    for c in sorted(seen, key=lambda x: ord(x)):
        b, codes, n = seen[c]
        shown = '␣' if c == ' ' else esc(c)
        keyrows.append(f'<tr><td class="c big">{shown}</td><td class="c mono">{ord(c)}</td>'
                       f'<td class="mono">{b}</td><td class="mono mm">{esc(" ".join(codes))}</td>'
                       f'<td class="c">{n}</td></tr>')

    left = title[:title.index('Guess')].strip()
    right = title[title.index('sentence') + 8:].strip()
    tl = ' '.join(f'<span class="tk"><span class="mono">{esc(t)}</span><b>{LET[t]}</b></span>' for t in left.split())
    tr = ' '.join(f'<span class="tk"><span class="mono">{esc(t)}</span><b>{LET[t]}</b></span>' for t in right.split())

    page = open(tpl).read()
    page = (page.replace('<!--ROWS-->', '\n'.join(rows))
                .replace('<!--KEYROWS-->', '\n'.join(keyrows))
                .replace('<!--TITLE_RAW-->', esc(title))
                .replace('<!--BODY_RAW-->', esc(body))
                .replace('<!--BODY_JS-->', json.dumps(body))
                .replace('<!--TITLE_L-->', tl)
                .replace('<!--TITLE_R-->', tr)
                .replace('<!--PLAIN-->', esc(plain))
                .replace('<!--NCHARS-->', str(len(body))))
    assert '<!--' not in page.replace('<!-- ', ''), 'unfilled placeholder'
    open(out, 'w').write(page)
    print('wrote', out, len(page), 'bytes; plaintext =', plain)


if __name__ == '__main__':
    main()
