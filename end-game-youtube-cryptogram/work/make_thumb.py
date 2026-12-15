"""Build img/thumb_panel.png: the cryptogram (from Schmeh's screenshot) + the decoded clue and the creator's verdict.
Run from the report folder: /opt/homebrew/bin/python3.11 work/make_thumb.py"""
from PIL import Image, ImageDraw, ImageFont
src = Image.open('img/PS-Cryptogramm.png').convert('RGB')
W = 1500
top = src.resize((W, round(src.height * W / src.width)), Image.LANCZOS)
H = 1000
im = Image.new('RGB', (W, H), (8, 10, 8))
im.paste(top, (0, 0))
d = ImageDraw.Draw(im)
f1 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 34)
f2 = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 33)
f3 = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 31)
y = top.height + 18
d.line((40, y - 8, W - 40, y - 8), fill=(60, 120, 60), width=2)
d.text((50, y), 'P.S. clue (Beaufort, key BOXENTRIQ):', font=f1, fill=(230, 230, 230)); y += 46
d.text((50, y), 'COMPUTERS WILL NOT HELP YOU WITH THIS ONE.', font=f2, fill=(120, 230, 120)); y += 52
d.text((50, y), 'Creator’s answer: the block is random — only the count matters:', font=f3, fill=(230, 230, 230)); y += 44
d.text((50, y), '105 letters + 49 digits = 154 characters', font=f2, fill=(255, 190, 90))
im.save('img/thumb_panel.png')
print(im.size, 'text ends at y', y + 40)
