"""Transcription of the DC bridge sign (Paleo-Hebrew script, Hebrew language).

Each line lists its glyphs in VISUAL left-to-right order as
(x0, x1, letter) in full-resolution pixels of src/9192Tuo.jpg; '|' marks a
word gap and '·' the one written word-divider dot.  The script is read
right-to-left, so every line is reversed for reading.  Glyph boxes get their
vertical extent from the ink inside the line band.

Outputs: results/transcription.json, results/plaintext.txt,
img/annotated.jpg, img/board.jpg (overlay base), img/glyph_sheet.jpg."""
import json, sys
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

ROOT = sys.argv[1]
S = 3024 / 1050
# line bands (preview-scale y0,y1) and glyphs (full-res x0,x1,letter)
LINES = [
 ('L1', (378, 460), [(207,312,'ה'),(317,387,'ת'),(402,532,'א'),'|',(637,707,'כ'),(707,782,'ו'),(812,882,'ר'),(887,1002,'ב')]),
 ('L2', (475, 548), [(592,697,'ה'),(697,787,'ו'),(807,897,'ה'),(957,1062,'י')]),
 ('L3', (548, 630), [(294,369,'כ'),(384,484,'ל'),(459,564,'מ'),(589,619,'·'),(619,704,'ו'),(719,799,'נ'),(799,909,'ה'),(889,979,'ל'),(989,1089,'א')]),
 ('L4', (640, 735), [(654,774,'מ'),(784,869,'ל'),(894,1024,'ע'),(1004,1100,'ה')]),
 ('L5', (760, 845), [(371,471,'ל'),(476,556,'א'),(566,626,'ר'),(621,706,'ש'),(756,866,'י'),'|',(936,1016,'ע'),(1016,1096,'מ'),(1076,1206,'ש')]),
 ('L6', (852, 915), [(836,958,'ה'),(958,1046,'ו'),(1046,1176,'ה'),(1176,1276,'י')]),
 ('L7', (912, 995), [(764,859,'ו'),(889,969,'נ'),(959,1089,'ה'),(1089,1189,'ל'),(1189,1300,'א')]),
 ('L8', (998, 1075), [(419,519,'ד'),(529,629,'ח'),(669,789,'א'),'|',(879,999,'ה'),(999,1089,'ו'),(1109,1219,'ה'),(1269,1355,'י')]),
 ('R1', (355, 460), [(1546,1676,'ה'),(1666,1771,'מ'),(1811,1901,'ו'),(1946,2046,'ק')]),
 ('R2', (488, 612), [(1311,1426,'ו'),'|',(1586,1736,'ה'),(1736,1841,'ו'),(1876,2026,'ה'),(2056,2191,'י')]),
 ('R3', (632, 730), [(1623,1723,'ו'),(1748,1823,'צ'),(1858,1968,'ו'),(1993,2100,'פ'),(2098,2258,'י')]),
 ('R4', (748, 845), [(1441,1551,'ו'),'|',(1686,1826,'ה'),(1816,1896,'כ'),(1926,2006,'ב'),(2046,2156,'י'),(2206,2336,'ע')]),
 ('R5', (842, 928), [(1805,1900,'ו'),(1930,2000,'ס'),(2030,2120,'ו'),(2120,2200,'נ'),(2240,2350,'י')]),
 ('R6', (928, 1020), [(1440,1540,'ה'),(1540,1578,'כ'),(1578,1628,'נ'),(1628,1700,'פ'),(1700,1800,'י'),(1790,1880,'מ'),'|',(1930,2050,'ה'),(2050,2135,'כ'),(2130,2205,'נ'),(2195,2295,'ש'),(2298,2410,'מ')]),
]
FINAL = {'כ': 'ך', 'מ': 'ם', 'נ': 'ן', 'פ': 'ף', 'צ': 'ץ'}
PHOEN = {'א':'𐤀','ב':'𐤁','ג':'𐤂','ד':'𐤃','ה':'𐤄','ו':'𐤅','ז':'𐤆','ח':'𐤇','ט':'𐤈','י':'𐤉','כ':'𐤊','ל':'𐤋','מ':'𐤌','נ':'𐤍','ס':'𐤎','ע':'𐤏','פ':'𐤐','צ':'𐤑','ק':'𐤒','ר':'𐤓','ש':'𐤔','ת':'𐤕','·':'·'}
LATIN = {'א':'ʾ','ב':'b','ג':'g','ד':'d','ה':'h','ו':'w','ז':'z','ח':'ḥ','ט':'ṭ','י':'y','כ':'k','ל':'l','מ':'m','נ':'n','ס':'s','ע':'ʿ','פ':'p','צ':'ṣ','ק':'q','ר':'r','ש':'š','ת':'t','·':'·'}

img = cv2.imread(f'{ROOT}/src/9192Tuo.jpg')
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY).astype(np.float32)
bg = cv2.GaussianBlur(gray, (0, 0), 40)
ink = ((gray / (bg + 1)) < 0.72).astype(np.uint8)
ink = cv2.morphologyEx(ink, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))

def finalise(word):
    return word[:-1] + FINAL.get(word[-1], word[-1]) if word else word

lines_out = []
gid = 0
for name, (py0, py1), items in LINES:
    y0, y1 = int(py0 * S), int(py1 * S)
    glyphs = []
    words = [[]]
    for it in items:
        if it == '|':
            words.append([]); continue
        x0, x1, let = it
        band = ink[y0:y1, x0:x1]
        rows = np.where(band.sum(1) > 0)[0]
        cols = np.where(band.sum(0) > 0)[0]
        box = [int(x0 + cols.min()), int(y0 + rows.min()), int(x0 + cols.max()), int(y0 + rows.max())]
        g = {'id': gid, 'line': name, 'letter': let, 'box': box}
        gid += 1
        glyphs.append(g)
        if let == '·':
            words.append([]); continue
        words[-1].append(g)
    # reading order: right-to-left
    words = [list(reversed(w)) for w in reversed(words) if w]
    for wi, w in enumerate(words):
        for ci, g in enumerate(w):
            g['word'] = wi; g['pos'] = ci
    lines_out.append({'line': name, 'column': 'left' if name[0] == 'L' else 'right',
                      'words': [''.join(g['letter'] for g in w) for w in words],
                      'glyph_ids_reading_order': [[g['id'] for g in w] for w in words],
                      'glyphs': glyphs})

# assemble running text: a lone ו at the end of a right-column line is the
# conjunction prefix of the first word on the next line
def column_text(col):
    out = []
    carry = ''
    for L in lines_out:
        if L['column'] != col: continue
        ws = L['words'][:]
        if carry:
            ws[0] = carry + ws[0]; carry = ''
        if ws[-1] == 'ו' and col == 'right':
            carry = ws.pop()
        out.extend(ws)
    return out

left = column_text('left'); right = column_text('right')
res = {'image': 'src/9192Tuo.jpg', 'image_size': [3024, 4032], 'lines': lines_out,
       'left_words': left, 'right_words': right,
       'left_text': ' '.join(finalise(w) for w in left),
       'right_text': ' '.join(finalise(w) for w in right),
       'letter_count': sum(1 for L in lines_out for g in L['glyphs'] if g['letter'] != '·')}
json.dump(res, open(f'{ROOT}/results/transcription.json', 'w'), ensure_ascii=False, indent=1)
with open(f'{ROOT}/results/plaintext.txt', 'w') as f:
    f.write('Line-by-line (as written, right-to-left, square Hebrew letters; final forms added):\n')
    for L in lines_out:
        f.write(f"{L['line']}: {' '.join(finalise(w) for w in L['words'])}\n")
    f.write('\nLeft column:  ' + res['left_text'] + '\n')
    f.write('Right column: ' + res['right_text'] + '\n')
    f.write('\nPaleo-Hebrew (Unicode Phoenician block):\n')
    f.write('Left:  ' + ' '.join(''.join(PHOEN[c] for c in w) for w in left) + '\n')
    f.write('Right: ' + ' '.join(''.join(PHOEN[c] for c in w) for w in right) + '\n')
    f.write('\nTransliteration:\n')
    f.write('Left:  ' + ' '.join(''.join(LATIN[c] for c in w) for w in left) + '\n')
    f.write('Right: ' + ' '.join(''.join(LATIN[c] for c in w) for w in right) + '\n')
print(open(f'{ROOT}/results/plaintext.txt').read())
print('letters', res['letter_count'])

# ---- images -------------------------------------------------------------
BX0, BY0, BX1, BY1 = 0, int(330 * S), int(890 * S), int(1150 * S)   # board crop
board = Image.open(f'{ROOT}/src/9192Tuo.jpg').crop((BX0, BY0, BX1, BY1))
bw = 1280
scale = bw / board.width
board_s = board.resize((bw, int(board.height * scale)), Image.LANCZOS)
board_s.save(f'{ROOT}/img/board.jpg', quality=86)
font = ImageFont.truetype('/Library/Fonts/Arial Unicode.ttf', 30)
ann = board_s.copy(); dr = ImageDraw.Draw(ann)
for L in lines_out:
    for g in L['glyphs']:
        x0, y0, x1, y1 = g['box']
        b = [(x0 - BX0) * scale, (y0 - BY0) * scale, (x1 - BX0) * scale, (y1 - BY0) * scale]
        dr.rectangle(b, outline=(220, 40, 30), width=2)
        t = g['letter']
        tw = dr.textlength(t, font=font)
        cx = (b[0] + b[2]) / 2
        dr.rectangle([cx - tw / 2 - 3, b[3] + 1, cx + tw / 2 + 3, b[3] + 33], fill=(255, 255, 255))
        dr.text((cx - tw / 2, b[3] + 0), t, fill=(20, 60, 190), font=font)
ann.save(f'{ROOT}/img/annotated.jpg', quality=86)
res['board_crop'] = [BX0, BY0, BX1, BY1]; res['board_scale'] = scale
json.dump(res, open(f'{ROOT}/results/transcription.json', 'w'), ensure_ascii=False, indent=1)

# glyph sheet: every glyph as a 72x72 cell, grouped by letter (for the key table)
order = 'אבדהוחיכלמנסעפצקרשת·'
cells = {}
for L in lines_out:
    for g in L['glyphs']:
        cells.setdefault(g['letter'], []).append(g)
CELL = 72
maxn = max(len(v) for v in cells.values())
sheet = Image.new('RGB', (CELL * maxn, CELL * len(order)), (255, 255, 255))
src = Image.open(f'{ROOT}/src/9192Tuo.jpg')
sprite = {}
for r, let in enumerate(order):
    for c, g in enumerate(cells.get(let, [])):
        x0, y0, x1, y1 = g['box']
        pad = 8
        cr = src.crop((x0 - pad, y0 - pad, x1 + pad, y1 + pad))
        cr.thumbnail((CELL - 4, CELL - 4), Image.LANCZOS)
        sheet.paste(cr, (c * CELL + (CELL - cr.width) // 2, r * CELL + (CELL - cr.height) // 2))
        sprite.setdefault(let, []).append([c * CELL, r * CELL, g['id']])
sheet.save(f'{ROOT}/img/glyph_sheet.jpg', quality=88)
json.dump({'cell': CELL, 'sprite': sprite}, open(f'{ROOT}/results/glyph_sheet.json', 'w'), ensure_ascii=False)
