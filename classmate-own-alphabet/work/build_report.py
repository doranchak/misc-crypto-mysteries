"""Build index.html from the transcription data (work/transcription.py).
usage: python3.11 work/build_report.py"""
import sys, json, collections, html
sys.path.insert(0, 'work')
from transcription import GLYPHS, LINES

# Stroke drawings of each glyph (viewBox 0 0 20 30), my approximations of the classmate's shapes.
SVG = {
 'A': 'M6 6V16M13 4V20Q13 26 6 28', 'B': 'M4 7L6 11M9 3V27M15 8Q11 13 14 19',
 'C': 'M4 26V5H16M10 10L12 16', 'D': 'M3 9H17M10 3V25M6 15Q3 21 7 25M15 15V22',
 'E': 'M4 8L13 19M5 25H15M16 7V14', 'E2': 'M4 8L13 19M5 25H15M17 5V21',
 'F': 'M6 3V12M6 16V27M14 10Q10 15 13 20', 'G': 'M2 22L12 4M6 27L17 8M16 18V27',
 'H': 'M4 15L11 26M11 3V26M16 8V15', 'I': 'M5 6L7 12M3 24L17 10M12 3V27',
 'K': 'M4 4V27M4 6H15M15 6V24', 'L': 'M6 3V27M10 9L15 6M10 15L15 12', 'L2': 'M6 3V27M8 13L15 5',
 'M': 'M3 5H17M13 5V25M3 25H17', 'N': 'M3 5H17M7 5V25M3 25H17', 'N2': 'M16 5H5V25H16',
 'O': 'M6 3V27M15 9Q10 15 15 22', 'O2': 'M8 3Q2 15 8 27M15 3Q9 15 15 27',
 'R': 'M4 5H16V25H4', 'S': 'M3 13H17M13 3L6 27M9 17L13 22', 'T': 'M3 25L11 12M13 3V27',
 'U': 'M5 5V24M3 24H11M15 4V26', 'V': 'M5 4V26M11 8V24H18', 'W': 'M4 3V27M16 7H9V24H16',
 'X': 'M3 8L13 22M3 23L13 8M16 4V27', 'Y': 'M10 3V27M5 6L7 10M11 17L17 23',
 'q?': 'M4 26V5H16', 'j?': 'M14 4V24L5 26',
 '1': 'M7 9L12 4M12 4V27', '3': 'M3 8L8 11M3 14L8 17M12 3V27',
 '4': 'M3 6L8 9M3 12L8 15M3 18L8 21M12 3V27', '5': 'M3 6L8 9M3 12L8 15M3 18L8 21M12 3V27M2 16L18 13',
 '6': 'M10 3V27M3 13H17M4 6L7 10M16 6L13 10M4 21L7 17M16 21L13 17',
 '.': 'M4 26H16L10 15Z', '"': 'M10 4a3 3 0 1 0 .1 0', '…': 'M3 26h.1M10 26h.1M17 26h.1', '*': 'M10 5L16 15L10 25L4 15ZM13 12h.1',
}
IMG = {'.': 'dot', '"': 'quote', '*': 'bullet', '…': 'ellipsis', 'q?': 'q', 'j?': 'j'}
cnt = collections.Counter(g for _, _, ws in LINES for w in ws for g in w['g'])
data = {'lines': [{'k': k, 'lab': lab, 'w': ws} for k, lab, ws in LINES],
        'glyphs': {c: {'l': GLYPHS[c][0], 'd': GLYPHS[c][1], 'p': SVG[c], 'img': 'img/glyphs/%s.png' % IMG.get(c, c), 'n': cnt.get(c, 0)} for c in GLYPHS}}
assert set(SVG) == set(GLYPHS)

# key tables
def svg(c, h=30):
    return ('<svg class="gl" viewBox="0 0 20 30" style="height:%dpx"><path d="%s"/></svg>' % (h, SVG[c]))
by_letter = collections.defaultdict(list)
for c, (l, d) in GLYPHS.items(): by_letter[l].append(c)
order = [chr(i) for i in range(65, 91)] + list('013456') + ['.', '"', '…', '?']
rows1 = []
for l in order:
    cs = by_letter.get(l, [])
    if not cs:
        rows1.append('<tr><td class="L">%s</td><td colspan="4" class="muted small">not attested on the board</td></tr>' % l); continue
    for i, c in enumerate(cs):
        rows1.append('<tr%s><td class="L">%s</td><td class="code mono">%s</td><td>%s</td><td class="ex"><img src="%s" alt="%s"></td><td>%s <span class="muted">(%d&times;)</span></td></tr>' % (
            ' class="cont"' if i else '', l if i == 0 else '', html.escape(c), svg(c), data['glyphs'][c]['img'], html.escape(c), html.escape(GLYPHS[c][1]), cnt.get(c, 0)))
rows2 = []
for c in sorted(GLYPHS, key=lambda c: (-cnt.get(c, 0), c)):
    rows2.append('<tr><td class="code mono">%s</td><td>%s</td><td class="ex"><img src="%s" alt="%s"></td><td class="L">%s</td><td>%d</td></tr>' % (
        html.escape(c), svg(c), data['glyphs'][c]['img'], html.escape(c), html.escape(GLYPHS[c][0]), cnt.get(c, 0)))
plain_lines = []
for k, lab, ws in LINES:
    plain_lines.append('<div><span class="ln">%s</span>%s</div>' % (k, html.escape(' '.join(w['p'] for w in ws))))
code_lines = []
for k, lab, ws in LINES:
    code_lines.append('%-4s %s' % (k, ' | '.join(' '.join(w['g']) for w in ws)))
stats = ' &nbsp; '.join('<b>%s</b>&nbsp;%d' % (html.escape(c), n) for c, n in cnt.most_common())

tpl = open('work/report_template.html', encoding='utf-8').read()
out = (tpl.replace('%%DATA%%', json.dumps(data, ensure_ascii=False))
          .replace('%%KEY1%%', '\n'.join(rows1)).replace('%%KEY2%%', '\n'.join(rows2))
          .replace('%%PLAIN%%', '\n'.join(plain_lines)).replace('%%CODES%%', html.escape('\n'.join(code_lines)))
          .replace('%%STATS%%', stats).replace('%%NTOK%%', str(sum(cnt.values()))).replace('%%NCODE%%', str(len(cnt))))
open('index.html', 'w', encoding='utf-8').write(out)
print('index.html', len(out), 'bytes;', sum(cnt.values()), 'glyph tokens')
