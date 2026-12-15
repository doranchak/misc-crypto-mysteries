#!/usr/bin/env python3
"""Fill the generated blocks of ../index.html (between <!--BEGIN:x--> and <!--END:x--> markers)
from ../results/*.  Idempotent.  Run after decrypt.py, variants.py, extract_cards.py, build_map.py:
    python3 -I build_report.py
"""
import os, sys, json, csv, html, re
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from decrypt import CODES, KEY1, KEY2, order, rcr_decrypt
ROOT = os.path.join(HERE, '..')
sol = json.load(open(os.path.join(ROOT, 'results', 'solution.json')))
E = html.escape

TITLES = ['A Tale of Two Cities', 'The Glass Ballerina', 'Further Instructions', 'Every Man for Himself',
          'The Cost of Living', 'I Do', 'Not in Portland', 'Flashes Before Your Eyes',
          'Stranger in a Strange Land', 'Tricia Tanaka Is Dead', 'Enter 77', 'Par Avion',
          'The Man from Tallahassee', 'Exposé', 'Left Behind', 'One of Us', 'Catch-22', 'D.O.C.',
          'The Brig', 'The Man Behind the Curtain', 'Greatest Hits', 'Through the Looking Glass (1)',
          'Through the Looking Glass (2)']
CHAPTERS = ['5:01', '16:34', '24:45', '32:29', '40:07', '49:59', '56:50', '1:03:22', '1:12:26', '1:18:08',
            '1:22:36', '1:32:10', '1:42:21', '1:50:20', '1:58:21', '2:05:21', '2:12:38', '2:16:53',
            '2:22:59', '2:32:15', '2:43:46', '2:50:40', '3:01:19']
VARIANTS = {
    3: 'KETS110 (r/codes post, spreadsheet, r/lost): the round glyph is the same shape as every other O; the decryption needs the letter O',
    6: '3HTIE0A (spreadsheet, r/lost)', 8: 'EARFE0E (spreadsheet, r/lost)',
    12: 'NC43HEQ in the r/codes post, corrected to NC43HEO by u/casualtea96; NC43HE0 (r/lost)',
    13: '1A00TPI (spreadsheet, r/lost)', 14: 'EFS3EK3 in the r/codes post (5 misread as F)',
    17: '525eh54 (u/red_ninjaaa, lower case)',
    23: 'six backslashes only (all sources agree): 23 &times; 7 &minus; 1 = 160 = 5 &times; 32 = 16 &times; 10',
}
sheet = list(csv.reader(open(os.path.join(ROOT, 'src', 'community_spreadsheet_aquillalogan.csv'), encoding='utf-8')))
FLASHDESC = {int(r[0]): r[9] for r in sheet[1:24] if r[0].isdigit()}
COORDS = re.findall(r'[A-K]\d+', sol['plaintext'][sol['plaintext'].index('SEASON3') + 7:])


def secs(t):
    v = 0
    for x in t.split(':'):
        v = v * 60 + int(x)
    return v


def cls(ch):
    if ch in '\\/':
        return 'pad'
    if ch.isdigit():
        return 'dig'
    return 'let'


def transcription():
    rows = ['<table class="tr"><thead><tr><th>Ep</th><th>Title (card)</th><th>Chapter</th><th>Code on the card (frame crop)</th>'
            '<th>Read as</th><th>Other readings</th><th>Decoded square</th><th>Photo kept during the flash (spreadsheet notes)</th></tr></thead><tbody>']
    for n in range(1, 24):
        t = CHAPTERS[n - 1]
        rows.append('<tr><td>S3E%d</td><td>%s</td><td><a href="https://www.youtube.com/watch?v=rqaR-e2et3U&amp;t=%ds">%s</a></td>'
                    '<td><a href="img/cards/ep%02d_card.jpg"><img class="code" src="img/codes/ep%02d_code.jpg" alt="code E%d"></a></td>'
                    '<td class="mono big">%s</td><td class="small">%s</td><td class="mono big">%s</td><td class="small">%s</td></tr>'
                    % (n, E(TITLES[n - 1]), secs(t) - 1, t, n, n, n, E(CODES[n - 1]), VARIANTS.get(n, ''), COORDS[n - 1],
                       E(FLASHDESC.get(n, ''))))
    rows.append('</tbody></table>')
    return '\n'.join(rows)


def keytable(key, label):
    rk = order(key)
    h = ['<table class="kt"><tr><th>%s position</th>' % label] + ['<td>%d</td>' % (i + 1) for i in range(len(key))] + ['</tr>']
    h += ['<tr><th>key symbol</th>'] + ['<td class="mono">%s</td>' % c for c in key] + ['</tr>']
    h += ['<tr><th>alphabetical / numerical rank</th>'] + ['<td><b>%d</b></td>' % (r + 1) for r in rk] + ['</tr></table>']
    return ''.join(h)


def grid(text, w, header=None, cap=''):
    h = ['<table class="grid">']
    if cap:
        h.append('<caption>%s</caption>' % cap)
    if header is not None:
        h.append('<tr>' + ''.join('<th>%s</th>' % E(str(x)) for x in header) + '</tr>')
    for r0 in range(0, len(text), w):
        h.append('<tr>' + ''.join('<td class="%s">%s</td>' % (cls(c), E(c)) for c in text[r0:r0 + w]) + '</tr>')
    h.append('</table>')
    return ''.join(h)


def steps():
    ct = sol['ciphertext']; mid = sol['intermediate']; pt = sol['plaintext_raw']
    s1 = sorted(KEY1); s2 = sorted(KEY2)
    out = []
    out.append('<h4>Stage 1 &mdash; key 1 (32 columns)</h4>')
    out.append('<p>(a) The 160 ciphertext symbols written in 5 rows of 32 under the <em>sorted</em> key 1:</p>')
    out.append('<div class="scroll">' + grid(ct, 32, s1) + '</div>')
    out.append('<p>(b) Columns moved back into key order (SHESAIDSHEKNOWSYOURBEARDSFAKETOM). Ties are taken left to right '
               '(the first A of the key gets the first A column, &hellip;). Read by rows = intermediate text:</p>')
    out.append('<div class="scroll">' + grid(mid, 32, list(KEY1)) + '</div>')
    out.append('<h4>Stage 2 &mdash; key 2 (10 columns)</h4>')
    out.append('<div class="flex"><div><p>(c) Intermediate in 16 rows of 10 under the sorted key 2 (1122344568):</p>' +
               grid(mid, 10, s2) + '</div>')
    out.append('<div><p>(d) Columns moved into the order 4 8 1 5 1 6 2 3 4 2; read by rows:</p>' + grid(pt, 10, list(KEY2)) +
               '</div></div>')
    return '\n'.join(out)


def fullmap():
    """Plaintext position -> ciphertext position (episode card, character)."""
    ct = sol['ciphertext']; w1 = len(KEY1); w2 = len(KEY2)
    r1 = order(KEY1); r2 = order(KEY2)
    f1 = lambda k: (k // w1) * w1 + r1[k % w1]   # mid[k] = ct[f1(k)]
    f2 = lambda j: (j // w2) * w2 + r2[j % w2]   # pt[j] = mid[f2(j)]
    src = [f1(f2(j)) for j in range(160)]
    pt = sol['plaintext_raw']
    assert all(pt[j] == ct[src[j]] for j in range(160))
    h = ['<table class="grid fm"><caption>Plaintext (16 &times; 10, reading order) &mdash; each cell: symbol, then the card '
         'it comes from (E<i>n</i>) and the character position on that card (&middot;1&ndash;7)</caption>']
    for r in range(16):
        h.append('<tr>' + ''.join('<td class="%s">%s<span>E%d&middot;%d</span></td>' % (
            cls(pt[j]), E(pt[j]), src[j] // 7 + 1, src[j] % 7 + 1) for j in range(r * 10, r * 10 + 10)) + '</tr>')
    h.append('</table>')
    inv = {s: j for j, s in enumerate(src)}
    h.append('<table class="grid fm"><caption>Ciphertext (23 cards &times; 7) &mdash; each cell: symbol, then its '
             'position in the 160-symbol plaintext (1&ndash;138 = message, 139&ndash;160 = slash padding)</caption>')
    for n in range(23):
        cells = ''.join('<td class="%s">%s<span>%d</span></td>' % (cls(ct[n * 7 + k]), E(ct[n * 7 + k]), inv[n * 7 + k] + 1)
                        for k in range(7) if n * 7 + k < 160)
        h.append('<tr><th>E%d</th>%s</tr>' % (n + 1, cells))
    h.append('</table>')
    return '\n'.join(h)


def logs():
    out = []
    for f in ['decrypt_log.txt', 'variants_log.txt', 'map_log.txt']:
        out.append('<h4>results/%s</h4><pre>%s</pre>' % (f, E(open(os.path.join(ROOT, 'results', f)).read())))
    return '\n'.join(out)


def fill(doc, name, content):
    a = '<!--BEGIN:%s-->' % name; b = '<!--END:%s-->' % name
    i = doc.index(a) + len(a); j = doc.index(b)
    return doc[:i] + '\n' + content + '\n' + doc[j:]


if __name__ == '__main__':
    p = os.path.join(ROOT, 'index.html')
    doc = open(p, encoding='utf-8').read()
    doc = fill(doc, 'transcription', transcription())
    doc = fill(doc, 'key1', keytable(KEY1, 'key 1'))
    doc = fill(doc, 'key2', keytable(KEY2, 'key 2'))
    doc = fill(doc, 'steps', steps())
    doc = fill(doc, 'fullmap', fullmap())
    doc = fill(doc, 'logs', logs())
    assert '{{' not in doc and '{%' not in doc
    open(p, 'w', encoding='utf-8').write(doc)
    print('index.html filled')
