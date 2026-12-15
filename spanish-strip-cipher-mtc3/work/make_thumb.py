"""Thumbnail panel: Part 1 ciphertext numbers with the recovered letters under them (coloured by letter),
plus the original Part 3 telegram (unsolved). Writes ../img/thumb_panel.png (1500x1000)."""
import colorsys, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from keys_parts12 import CYCLES1
ct = (ROOT / "src/ct1.txt").read_text().split()
key = {h: l for l, hs in CYCLES1.items() for h in hs.split()}
W, H = 1500, 1000
im = Image.new("RGB", (W, H), (253, 252, 248)); dr = ImageDraw.Draw(im)
def font(sz, bold=False):
    for p in ["/System/Library/Fonts/Menlo.ttc", "/System/Library/Fonts/Supplemental/Courier New.ttf"]:
        try: return ImageFont.truetype(p, sz, index=1 if bold else 0)
        except Exception: pass
    return ImageFont.load_default()
ft, fn, fl, fs = font(44, True), font(22), font(30, True), font(26)
dr.text((40, 25), "Spanish Strip Cipher (MTC3)", font=ft, fill=(150, 30, 30))
dr.text((40, 85), "Part 1 solved: EL MINISTRO MARINA Y AIRE A PRESIDENTE GOBIERNO VASCO ...", font=fs, fill=(30, 30, 30))
cw, ch, x0, y0, per = 58, 70, 40, 135, 24
for i, n in enumerate(ct[:per * 5]):
    r, c = divmod(i, per); x, y = x0 + c * cw, y0 + r * (ch + 8)
    l = key[n]; hval = ((ord(l) - 65) * 137 % 360) / 360
    rr, gg, bb = colorsys.hls_to_rgb(hval, 0.9, 0.7)
    dr.rounded_rectangle([x, y, x + cw - 4, y + ch], 6, fill=(int(rr * 255), int(gg * 255), int(bb * 255)), outline=(200, 200, 200))
    dr.text((x + 12, y + 4), n, font=fn, fill=(80, 80, 80))
    dr.text((x + 17, y + 32), l, font=fl, fill=(20, 20, 20))
tel = Image.open(ROOT / "img/part3_original_telegram.jpg").convert("RGB")
tel = tel.crop((60, 170, 1100, 450)); tel = tel.resize((1420, int(280 * 1420 / 1040)))
im.paste(tel, (40, 560))
dr.text((40, 525), "Part 3, original telegram Bilbao-Madrid, 7 Aug 1936: unsolved", font=fs, fill=(150, 30, 30))
im.save(ROOT / "img/thumb_panel.png"); print(im.size)
