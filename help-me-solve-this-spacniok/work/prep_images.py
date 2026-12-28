"""Make the rotated working image and the web-sized figures from the original photo.
The photo is sideways: rotating it 90 degrees counter-clockwise puts the letters upright
(they then match the Phoenician letter forms), with the red margin on the right."""
import os
from PIL import Image
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = Image.open(os.path.join(root, 'src/reddit/iopgn3t0aedf1.jpg'))
ccw = src.rotate(90, expand=True)                      # 4000 x 3000
ccw.save(os.path.join(root, 'img/ccw_full.jpg'), quality=82)
src.resize((750, 1000), Image.LANCZOS).save(os.path.join(root, 'img/note_original.jpg'), quality=85)
c = ccw.crop((0, 420, 3200, 2300))
c.resize((1500, int(1500 * c.height / c.width)), Image.LANCZOS).save(os.path.join(root, 'img/note_rotated.jpg'), quality=85)
t = ccw.crop((780, 560, 3080, 2160))
t.resize((1600, int(1600 * t.height / t.width)), Image.LANCZOS).save(os.path.join(root, 'img/text_rotated.jpg'), quality=86)
print('ok')
