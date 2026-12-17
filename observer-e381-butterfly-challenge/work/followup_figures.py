# Report figures for the follow-up post 1ym8rzb: downscaled preview, an enlarged crop of the pseudo-glyphs,
# and a crop of the red LSB plane in the background.
import os
import numpy as np
from PIL import Image
here = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(here, '..', 'src', 'evpggjjx3x7i1.png')).convert('RGB')
out = os.path.join(here, '..', 'img')
im.resize((960, 540), Image.LANCZOS).save(os.path.join(out, 'followup_preview.jpg'), quality=88)
c = im.crop((0, 120, 420, 330)); c.resize((c.width * 2, c.height * 2), Image.LANCZOS).save(os.path.join(out, 'followup_glyphs_leftwing.png'))
c = im.crop((680, 440, 1000, 640)); c.resize((c.width * 2, c.height * 2), Image.LANCZOS).save(os.path.join(out, 'followup_glyphs_body.png'))
a = np.asarray(im)
p = ((a[:, :, 0] & 1) * 255).astype(np.uint8)
Image.fromarray(p).crop((0, 0, 300, 150)).resize((600, 300), Image.NEAREST).save(os.path.join(out, 'followup_lsb_red_corner.png'))
