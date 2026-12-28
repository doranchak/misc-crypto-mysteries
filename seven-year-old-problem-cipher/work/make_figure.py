"""Draw the method figure (square + clockwise reading of one pair) -> img/clockwise-bifid.png"""
from PIL import Image, ImageDraw, ImageFont
import math
W, H = 1500, 1000
im = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(im)
F = lambda s, b=False: ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf' if b else '/System/Library/Fonts/Supplemental/Arial.ttf', s)
M = ImageFont.truetype('/System/Library/Fonts/Menlo.ttc', 30)
G = 'ABCDEFGHIJLMNOPQRSTUVWXYZ'
x0, y0, cs = 90, 200, 100
d.text((x0, 40), 'Clockwise Bifid (period 2), alphabetical square without K', font=F(46, True), fill=(20, 20, 20))
d.text((x0, 110), 'r/codes vl228z  \u2022  "This cipher solved a seven year old problem"  \u2022  u/notquitepsychotic 2022', font=F(28), fill=(90, 90, 90))
hl = {(2, 3): (255, 214, 150), (3, 4): (255, 214, 150), (4, 3): (170, 215, 255)}
for i in range(5):
    d.text((x0 + 40 + i * cs + 30, y0 - 5), str(i + 1), font=F(30, True), fill=(120, 120, 120))
    d.text((x0 - 5, y0 + 40 + i * cs + 25), str(i + 1), font=F(30, True), fill=(120, 120, 120))
for r in range(5):
    for c in range(5):
        X, Y = x0 + 40 + c * cs, y0 + 40 + r * cs
        d.rectangle([X, Y, X + cs, Y + cs], outline=(60, 60, 60), width=2, fill=hl.get((r, c), (250, 250, 250)))
        d.text((X + 30, Y + 22), G[r * 5 + c], font=F(52, True), fill=(30, 30, 30))
# example pair O U
bx = 720
d.text((bx, 230), 'plaintext pair  O U', font=F(40, True), fill=(150, 80, 0))
d.text((bx, 290), 'O = row 3, col 4     U = row 4, col 5', font=F(30), fill=(60, 60, 60))
# 2x2 block
gx, gy, g = bx + 120, 380, 120
labels = [['3', '4'], ['4', '5']]
names = [['R1', 'R2'], ['C1', 'C2']]
for r in range(2):
    for c in range(2):
        X, Y = gx + c * g, gy + r * g
        d.rectangle([X, Y, X + g, Y + g], outline=(40, 40, 40), width=3, fill=(255, 240, 215) if r == 0 else (225, 240, 255))
        d.text((X + 42, Y + 25), labels[r][c], font=F(54, True), fill=(20, 20, 20))
        d.text((X + 6, Y + 4), names[r][c], font=F(20), fill=(110, 110, 110))
d.text((gx - 110, gy + 40), 'rows', font=F(28), fill=(150, 80, 0)); d.text((gx - 110, gy + g + 40), 'cols', font=F(28), fill=(30, 90, 170))
# clockwise arrow around block
cx, cy, rad = gx + g, gy + g, 175
pts = [(cx + rad * math.cos(math.radians(a)), cy + rad * math.sin(math.radians(a))) for a in range(-150, 175, 4)]
d.line(pts, fill=(200, 40, 40), width=6)
ex, ey = pts[-1]; d.polygon([(ex - 20, ey + 6), (ex + 20, ey + 6), (ex, ey - 30)], fill=(200, 40, 40))
d.text((gx + 2 * g + 70, gy - 40), 'read clockwise', font=F(30, True), fill=(200, 40, 40))
d.text((gx + 2 * g + 70, gy), 'R1 R2 C2 C1', font=F(30), fill=(200, 40, 40))
d.text((bx, 680), '3 4 | 5 4   \u2192   (3,4) = O   (5,4) = Y', font=F(38, True), fill=(20, 20, 20))
d.text((bx, 740), 'ciphertext pair  O Y', font=F(40, True), fill=(30, 90, 170))
d.text((x0, 790), 'OYUGGSQYWROSDJWMAETOQDTRRSTOHUTJLXWTOSFSROSJCRHFFOGSFBPHFXQWF...', font=M, fill=(70, 70, 70))
d.text((x0, 840), 'OURWHITEWINTERWHEATSTARTSITSJOURNEYINTHETHUMBOFMICHIGAN...', font=M, fill=(0, 110, 40))
d.text((x0, 905), 'Decrypt: ct1 = (R1,R2), ct2 = (C2,C1)  \u2192  p1 = (R1,C1), p2 = (R2,C2).  K is written as C.', font=F(28), fill=(90, 90, 90))
im.save('img/clockwise-bifid.png', optimize=True)
