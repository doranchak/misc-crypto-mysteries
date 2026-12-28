"""Draw the D&D text's letter counts on a QWERTY keyboard (img/keyboard_heatmap.png).
usage: python3.11 -I make_keyboard_figure.py <ciphertext.txt> <out.png>"""
import sys, re, collections
from PIL import Image, ImageDraw, ImageFont
ct = open(sys.argv[1]).read().strip()
s = re.sub('[^a-z]', '', ct.lower()); C = collections.Counter(s); mx = max(C.values())
ROWS = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']; OFF = [0, 0.25, 0.75]
LEFT = set('qwertasdfgzxcvb')
K = 96; W = int(K * 10.6) + 40; H = 3 * K + 250
img = Image.new('RGB', (W, H), 'white'); d = ImageDraw.Draw(img)
def font(sz, bold=False):
    for p in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf' if bold else '/System/Library/Fonts/Supplemental/Arial.ttf', '/Library/Fonts/Arial.ttf']:
        try: return ImageFont.truetype(p, sz)
        except Exception: pass
    return ImageFont.load_default()
fL, fS, fT, fM = font(40, True), font(20), font(22, True), font(19)
d.text((20, 12), 'Letter counts of the D&D note on a QWERTY keyboard', fill='#222', font=fT)
d.text((20, 42), 'blue = left hand, orange = right hand; darker = more frequent; grey = never used', fill='#555', font=fM)
y0 = 80
for r, row in enumerate(ROWS):
    for i, c in enumerate(row):
        x = 20 + int((i + OFF[r]) * K); y = y0 + r * K
        n = C.get(c, 0)
        if n == 0: col = (238, 238, 238)
        else:
            t = 0.25 + 0.75 * n / mx
            base = (37, 99, 235) if c in LEFT else (234, 88, 12)
            col = tuple(int(255 - t * (255 - b)) for b in base)
        d.rounded_rectangle([x + 3, y + 3, x + K - 3, y + K - 3], radius=10, fill=col, outline='#888', width=2)
        d.text((x + 14, y + 10), c.upper(), fill='#111' if n else '#aaa', font=fL)
        if n: d.text((x + K - 40, y + K - 32), str(n), fill='#111', font=fS)
# center divider
xm = 20 + int(5 * K) - 2
d.line([(xm, y0 - 4), (xm, y0 + K)], fill='#444', width=3); d.line([(xm + K // 4, y0 + K), (xm + K // 4, y0 + 2 * K)], fill='#444', width=3); d.line([(xm - K // 4 + 2, y0 + 2 * K), (xm - K // 4 + 2, y0 + 3 * K)], fill='#444', width=3)
yt = y0 + 3 * K + 20
lines = ['Nv tkrtjrivn re jykttjr, xrivj tvmwmh fhxx. Tvmwmhj jykrtjr nvm', 'xrivjivj nvmx, n jjxxev nvm vvnvm. Rmnvmr xmrwmvmx jr tkvmx, n jvtvmrx', 'jxvmrwjv. Xmrwmvmxjr nvm jykrtjrivn, jvm jr xmrwmvmr nvmrkx.']
fm = font(24)
for k, ln in enumerate(lines):
    x = 20
    for ch in ln:
        col = '#2563eb' if ch.lower() in LEFT else ('#ea580c' if ch.isalpha() else '#333')
        d.text((x, yt + k * 36), ch, fill=col, font=fm); x += d.textlength(ch, font=fm)
d.text((20, yt + 3 * 36 + 8), '73% of letter pairs inside words switch hands (shuffled letters: 50%); 78% of letters are index-finger keys', fill='#333', font=fM)
img.save(sys.argv[2]); print(img.size)
