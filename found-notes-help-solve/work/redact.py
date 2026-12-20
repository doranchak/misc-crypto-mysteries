"""Make privacy-redacted crops of the three r/Decoders 1ibx04g gallery images.
Originals are NOT stored in the repo (they hold e-mail addresses, a password-like
word, a surname, a photo location and thumbnails of personal photos).
usage: python3 -I redact.py <dir with img1.jpg img2.jpg img3.jpg> <out dir>"""
import sys
from PIL import Image, ImageDraw, ImageFilter
src, out = sys.argv[1], sys.argv[2]

def box(im, xy, label=None):
    d = ImageDraw.Draw(im)
    d.rectangle(xy, fill=(30, 30, 30))

# 1. pink note: crop to the paper, hide the surname on the "Eddy ..." line
im = Image.open(f"{src}/img1.jpg").convert("RGB")
box(im, (440, 1090, 830, 1175))          # surname
im.crop((60, 450, 1170, 2060)).save(f"{out}/note1-pink-note.jpg", quality=88)

# 2. song list: crop off status bar + photo-strip, hide e-mail + password-like word
im = Image.open(f"{src}/img2.jpg").convert("RGB")
box(im, (140, 1385, 920, 1510))          # e-mail address
box(im, (190, 1515, 600, 1690))          # word under it (password-like)
im.crop((0, 255, 1170, 2010)).save(f"{out}/note2-song-list.jpg", quality=88)

# 3. e-mail slip: crop off location header + photo-strip, hide both addresses, rotate upright
im = Image.open(f"{src}/img3.jpg").convert("RGB")
box(im, (270, 600, 880, 1850))
im = im.crop((0, 480, 1170, 2045)).rotate(90, expand=True)
im.save(f"{out}/note3-email-slip.jpg", quality=88)
print("ok")
