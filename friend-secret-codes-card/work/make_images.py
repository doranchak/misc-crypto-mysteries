#!/usr/bin/env python3
"""Make the web copy of the card photo and the per-puzzle crops used in index.html."""
import os
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
im = Image.open(os.path.join(ROOT, 'src', 'friend-secret-codes-card.png')).convert('RGB')
os.makedirs(os.path.join(ROOT, 'img'), exist_ok=True)
# full card for the visualizer (keeps the 2448x3264 pixel grid: coordinates stay valid)
im.save(os.path.join(ROOT, 'img', 'card.jpg'), quality=80, optimize=True, progressive=True)
CROPS = {
    'p1a': (230, 1250, 1180, 1900),
    'p1b': (1150, 900, 1450, 1400),
    'p1c': (1480, 960, 1830, 1590),
    'p2a': (580, 1950, 2130, 2350),
    'p2b': (250, 2380, 1000, 2950),
    'p3':  (1450, 2150, 1950, 2950),
    'box': (1450, 470, 2020, 830),
    'title': (600, 740, 1400, 920),
}
for k, box in CROPS.items():
    c = im.crop(box)
    if c.width > 900:
        c = c.resize((900, round(c.height * 900 / c.width)), Image.LANCZOS)
    c.save(os.path.join(ROOT, 'img', f'{k}.jpg'), quality=85, optimize=True)
    print(k, c.size)
