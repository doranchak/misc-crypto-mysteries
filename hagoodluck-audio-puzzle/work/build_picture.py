# Build the clean 637x430 picture (display orientation), restoring the hidden lower half of the bottom line
# with glyph templates for the reading HUMBLE DEEP SILVER BUNDLE; then use it to strip the bitmap out of the
# overlay region and compare blank-MCU runs of the overlay JPEG with those predicted from the picture.
import json, numpy as np
from PIL import Image, ImageDraw
full = np.array(Image.open('results/image_bmp_flipped.png')) == 0
nat = full[2::5, 2::5][:, :637].copy()
nat[419] = full[5*419, 2::5][:637]          # clean first sub-row of native row 419
nat[420:] = False
d = json.load(open('results/glyph_lines.json'))
bms = {i: np.array(b, bool) for i, b in enumerate(d['bitmaps'])}
place = {0:1, 1:0, 2:0, 3:0, 4:0, 5:0, 6:0, 7:-1, 8:0, 9:-1, 10:2, 11:0, 12:-1, 13:0, 14:0, 15:-1, 16:0,
         17:0, 18:0, 19:0, 20:0, 21:0, 22:0, 23:0}
KEYCLS = {'H':6,'U':11,'M':9,'B':18,'L':7,'E':1,'D':2,'P':12,'S':8,'I':17,'V':21,'R':0,'N':10}
# glyph left edges found by last_line_partial.py (box x0 of the matching template)
slots = [(5,'H'),(18,'U'),(32,'M'),(46,'B'),(62,'L'),(74,'E'),(101,'D'),(115,'E'),(129,'E'),(144,'P'),
         (170,'S'),(184,'I'),(200,'L'),(212,'V'),(226,'E'),(239,'R'),(267,'B'),(281,'U'),(294,'N'),
         (309,'D'),(325,'L'),(337,'E')]
GRID_TOP = 414
recon = np.zeros_like(nat)
for x0, ch in slots:
    cls = KEYCLS[ch]; b = bms[cls]; top = GRID_TOP + place[cls]
    for r in range(b.shape[0]):
        y = top + r
        if y >= 420:
            recon[y, x0:x0 + b.shape[1]] |= b[r]
        elif y >= 413:
            assert (nat[y, x0:x0 + b.shape[1]] | ~b[r]).all(), (ch, x0, y)   # template agrees with visible pixels
pic = nat | recon
Image.fromarray(np.where(pic, 0, 255).astype(np.uint8)).save('results/picture_637x430_reconstructed.png')
# display version: x2, reconstructed pixels in red
rgb = np.stack([np.where(pic, 0, 255)]*3, -1).astype(np.uint8)
rgb[recon] = [220, 30, 30]
Image.fromarray(rgb).resize((637*2, 430*2), Image.NEAREST).save('results/picture_reconstructed_x2.png')
np.save('results/picture_637x430.npy', pic)
print('reconstructed pixels:', int(recon.sum()))
