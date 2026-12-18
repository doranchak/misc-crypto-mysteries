"""Usage: python3.11 -I make_figure.py arizona_secret.png temple2016_secret.png out.png
Side-by-side crops of the 'secret' passage as rendered (headless Chrome, URL hash #!secret) in both Twine pages."""
import sys
from PIL import Image, ImageDraw, ImageFont
a = Image.open(sys.argv[1]).convert('RGB').crop((120, 50, 520, 270))
b = Image.open(sys.argv[2]).convert('RGB').crop((120, 50, 520, 270))
W, H, top = 400, 220, 54
out = Image.new('RGB', (2 * W + 12, H + top), (250, 250, 248))
out.paste(a, (0, top)); out.paste(b, (W + 12, top))
d = ImageDraw.Draw(out)
try:
    f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 15)
    g = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 12)
except Exception:
    f = g = ImageFont.load_default()
d.text((10, 8), 'Arizona Twine (Accounting+ ARG), built 25 Dec 2018', fill=(20, 20, 20), font=f)
d.text((10, 30), "passage 'secret': created 2016-06-19 18:49, map pos 16,3853", fill=(90, 90, 90), font=g)
d.text((W + 22, 8), 'The Temple of No, built 21 Jun 2016', fill=(20, 20, 20), font=f)
d.text((W + 22, 30), "passage 'secret': created 2016-06-19 18:49, map pos 16,3853", fill=(90, 90, 90), font=g)
out.save(sys.argv[3])
print(out.size)
