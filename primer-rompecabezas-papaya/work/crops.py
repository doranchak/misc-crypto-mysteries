import sys
from PIL import Image
D = sys.argv[1]
im = Image.open(f"{D}/src/user-supplied/post_image.jpg")
crops = {"key_row": (230, 800, 2950, 1185), "symbol_row": (90, 1270, 1680, 1600), "label": (1850, 1200, 3030, 1520)}
for n, b in crops.items():
    c = im.crop(b); c.save(f"{D}/img/{n}.jpg", quality=88); print(n, c.size)
