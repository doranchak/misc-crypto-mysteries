"""One exemplar crop per letter (original-pixel boxes), used for the key table and sheet."""
import sys
from PIL import Image, ImageDraw, ImageFont
SRC = '/Users/doranchak/projects/github/misc-crypto-mysteries/sumerian-cult-birthday-letter/images/original.png'
# letter: (x0, x1, line_center_y, source word)
EX = {
 'а': (245, 300, 1299, 'L09 раздраженая'),
 'б': (630, 700, 3168, 'L23 тебе'),
 'в': (145, 215, 1654, 'L11 вечно'),
 'г': (2255, 2310, 1654, 'L11 никогда'),
 'д': (2290, 2340, 1654, 'L11 никогда'),
 'е': (230, 262, 1654, 'L11 вечно'),
 'ж': (805, 862, 2592, 'L19 каждый'),
 'з': (2058, 2112, 2241, 'L16 за'),
 'и': (880, 935, 1654, 'L11 и'),
 'й': (278, 322, 1416, 'L10 свой'),
 'к': (100, 135, 2706, 'L20 как'),
 'л': (1672, 1745, 1654, 'L11 солнце'),
 'м': (1880, 1952, 2120, 'L15 слишком'),
 'н': (478, 526, 1890, 'L13 на'),
 'о': (375, 412, 1654, 'L11 вечно'),
 'п': (100, 195, 2232, 'L16 проснулась'),
 'р': (565, 603, 1654, 'L11 дурешь'),
 'с': (1578, 1620, 1654, 'L11 солнце'),
 'т': (1440, 1490, 1654, 'L11 ты'),
 'у': (508, 542, 1654, 'L11 дурешь'),
 'ф': (1395, 1475, 955, 'L06 Фатсхедеры'),
 'х': (1598, 1645, 2941, 'L22 сих'),
 'ц': (1788, 1842, 1654, 'L11 солнце'),
 'ч': (260, 300, 1654, 'L11 вечно'),
 'ш': (675, 742, 1654, 'L11 дурешь'),
 'щ': (1562, 1618, 1073, 'L07 плащ'),
 'ы': (1488, 1530, 1654, 'L11 ты'),
 'ь': (768, 828, 1654, 'L11 ь'),
 'э': (1625, 1685, 484, 'L02 эпифилума'),
 'ю': (965, 1020, 2706, 'L20 влюблёной'),
 'я': (698, 752, 1299, 'L09 раздраженая'),
 'У': (775, 838, 2941, 'L22 Уж (capital)'),
 '?U': (1205, 1295, 2941, 'L22 ?адал (capital, unread)'),
 '?э1': (1228, 1278, 2826, 'L21 этого'),
 '?э2': (945, 990, 2941, 'L22 это'),
}
def crop(x0, x1, yc, pad=6):
    im = Image.open(SRC)
    return im.crop((x0 - pad, yc - 62, x1 + pad, yc + 58))
if __name__ == '__main__':
    out = sys.argv[1]
    im = Image.open(SRC)
    cells = []
    for k, (x0, x1, yc, src) in EX.items():
        c = crop(x0, x1, yc)
        cells.append((k, c))
        if len(sys.argv) > 2:
            name = 'unknown' if k == '?U' else ('u%04x' % ord(k) if len(k) == 1 else None)
            if name: c.save(f'{sys.argv[2]}/{name}.png')
    cw = 110; ch = 150; cols = 12
    rows = (len(cells) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cw, rows * ch), 'white')
    d = ImageDraw.Draw(sheet)
    try:
        f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Unicode.ttf', 18)
    except Exception:
        f = None
    for i, (k, c) in enumerate(cells):
        r, q = divmod(i, cols)
        s = min(1.0, (cw - 6) / c.width)
        c2 = c.resize((int(c.width * s), int(c.height * s)))
        sheet.paste(c2, (q * cw + 3, r * ch + 26))
        d.text((q * cw + 6, r * ch + 2), k, fill='red', font=f)
    sheet.save(out)
