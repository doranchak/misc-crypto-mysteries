"""Build ../index.html and the glyph/word crops in ../images/ for the Abyss report.

Run from this folder:  /opt/homebrew/bin/python3.11 build_report.py
"""
import collections, html, os, re
import cv2, numpy as np
from data import CHART, CHART_LETTER, SHAPE, TEXT_EX, LINES

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
IMG = os.path.join(ROOT, 'images')
GL = os.path.join(IMG, 'crops')
os.makedirs(GL, exist_ok=True)

alpha = cv2.imread(os.path.join(IMG, 'alphabet.png'))
text = cv2.imread(os.path.join(IMG, 'text.png'))

def up(im, f=3):
    return cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_LANCZOS4)

# --- chart crops, with the red index numbers painted out ---
bg = np.array([228, 150, 172], np.uint8)  # BGR of the purple canvas
for n, (x0, x1, y0, y1) in CHART.items():
    c = alpha[y0:y1, x0:x1].copy()
    f = c.astype(int); b, g, r = f[:, :, 0], f[:, :, 1], f[:, :, 2]
    red = (g < 115) & (r > 110)
    c[red] = bg
    cv2.imwrite(os.path.join(GL, f'chart{n:02d}.png'), up(c, 2))

# --- one text example per letter ---
for L, (x0, x1, y0, y1) in TEXT_EX.items():
    cv2.imwrite(os.path.join(GL, f'text_{ord(L)}.png'), up(text[y0:y1, x0:x1], 3))

# --- line strips and word crops ---
for i, ((y0, y1), words, ru, en) in enumerate(LINES, 1):
    cv2.imwrite(os.path.join(GL, f'line{i}.jpg'), up(text[y0:y1, 80:960], 2), [cv2.IMWRITE_JPEG_QUALITY, 88])
    for k, (x0, x1, g, r, note) in enumerate(words, 1):
        cv2.imwrite(os.path.join(GL, f'w{i}_{k}.jpg'), up(text[y0:y1, x0:x1], 2), [cv2.IMWRITE_JPEG_QUALITY, 90])

# --- letter counts (glyph level, as written) ---
cnt = collections.Counter()
for (_, words, _, _) in LINES:
    for (_, _, g, _, _) in words:
        for ch in g:
            if ch != '?':
                cnt[ch] += 1
total = sum(cnt.values())

E = html.escape
def letter_card_chart(n):
    L = CHART_LETTER[n]
    tx = f'<img src="images/crops/text_{ord(L)}.png" alt="{L} in the text">' if L in TEXT_EX else '<span class="none">not in text</span>'
    c = cnt.get(L, 0)
    return (f'<div class="kc"><div class="L">{L.upper()}{L}</div>'
            f'<div class="pics"><img src="images/crops/chart{n:02d}.png" alt="chart glyph {n}">{tx}</div>'
            f'<div class="n">chart #{n} · {E(SHAPE[n])} · {c}× in text</div></div>')

cards = ''.join(letter_card_chart(n) for n in range(1, 31))
cards += ('<div class="kc extra"><div class="L">Щщ</div>'
          '<div class="pics"><span class="none">not on chart</span>'
          f'<img src="images/crops/text_{ord("щ")}.png" alt="щ in the text"></div>'
          '<div class="n">extra glyph used once in the text (in общем) · open hook, like C · 1×</div></div>')

lines_html = []
for i, ((y0, y1), words, ru, en) in enumerate(LINES, 1):
    chips = []
    for k, (x0, x1, g, r, note) in enumerate(words, 1):
        nt = f'<span class="nt">{E(note)}</span>' if note else ''
        cls = ' unc' if '?' in r else ''
        chips.append(f'<div class="w{cls}"><img src="images/crops/w{i}_{k}.jpg" alt="{E(r)}">'
                     f'<span class="ru">{E(r)}</span>{nt}</div>')
    lines_html.append(
        f'<div class="line"><div class="ln">Line {i}</div>'
        f'<img class="strip" src="images/crops/line{i}.jpg" alt="line {i} of the text">'
        f'<div class="words">{"".join(chips)}</div>'
        f'<p class="tr"><span class="rus">{E(ru)}</span><br><span class="eng">{E(en)}</span></p></div>')

def read(p):
    try:
        return open(os.path.join(HERE, p), encoding='utf-8').read()
    except OSError:
        return ''

def best_line(log):
    m = re.search(r'^(-?\d+\.\d)\s+(.+)$', log, re.M)
    return (m.group(1), m.group(2)) if m else ('?', '')

ru_log = read('solve_blind_ru.log')
ru_score, ru_text = best_line(ru_log)
mz = re.search(r'real best (\S+) vs null mean (\S+) sd (\S+)\s+z=(\S+)', ru_log)
null_mean, null_sd, z = (mz.group(2), mz.group(3), f'{float(mz.group(4)):.1f}') if mz else ('?', '?', '?')
lang_scores = {l: best_line(read(f'solve_blind_{l}.log'))[0] for l in ('ru', 'uk', 'en', 'de')}

page = open(os.path.join(HERE, 'template.html'), encoding='utf-8').read()
page = (page.replace('{{CARDS}}', cards)
            .replace('{{LINES}}', '\n'.join(lines_html))
            .replace('{{RU_SCORE}}', ru_score).replace('{{RU_TEXT}}', E(ru_text))
            .replace('{{NULL_MEAN}}', null_mean).replace('{{NULL_SD}}', null_sd).replace('{{Z}}', z)
            .replace('{{UK}}', lang_scores['uk']).replace('{{EN}}', lang_scores['en'])
            .replace('{{DE}}', lang_scores['de']).replace('{{TOTAL}}', str(total)))
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)
print('wrote index.html;', total, 'glyphs counted;', len(os.listdir(GL)), 'crops')
