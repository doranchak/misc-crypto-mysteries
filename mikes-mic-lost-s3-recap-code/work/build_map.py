#!/usr/bin/env python3
"""Place the 23 Season-3 'flash' boards on the 11x11 (A-K x 1-11) map grid using the
coordinates from the decrypted message, and build the code-transcription montage.

Run after extract_cards.py:   /opt/homebrew/bin/python3.11 -I build_map.py
Outputs: ../img/map_s3_columns_letters.png  (letter = column A..K left->right, number = row 1..11 top->bottom)
         ../img/map_s3_rows_letters.png     (transposed reading, letter = row)
         ../img/codes_montage.jpg, ../img/flash_montage.jpg, ../results/map_log.txt
"""
import os, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(HERE, '..', 'img')
sol = json.load(open(os.path.join(HERE, '..', 'results', 'solution.json')))
pt = sol['plaintext']
coords_txt = pt[pt.index('SEASON3') + len('SEASON3'):]
import re
COORDS = re.findall(r'[A-K]\d+', coords_txt)
assert len(COORDS) == 23 and ''.join(COORDS) == coords_txt, COORDS
T = 150  # tile size in px

try:
    FONT = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 18)
    FONT_S = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial.ttf', 14)
except Exception:
    FONT = FONT_S = ImageFont.load_default()


def tile(n):
    return Image.open(os.path.join(IMG, 'boards', 'ep%02d_flash_board.png' % n)).convert('RGB').resize((T, T), Image.LANCZOS)


def build(letter_is_column, out):
    M = 30
    W = Image.new('RGB', (M + 11 * T, M + 11 * T), (245, 245, 240))
    d = ImageDraw.Draw(W)
    for k in range(11):
        lab_l = 'ABCDEFGHIJK'[k]
        lab_n = str(k + 1)
        top = lab_l if letter_is_column else lab_n
        left = lab_n if letter_is_column else lab_l
        d.text((M + k * T + T // 2 - 6, 6), top, fill=(0, 0, 0), font=FONT)
        d.text((4, M + k * T + T // 2 - 9), left, fill=(0, 0, 0), font=FONT)
    for k in range(12):
        d.line([(M + k * T, M), (M + k * T, M + 11 * T)], fill=(200, 200, 200))
        d.line([(M, M + k * T), (M + 11 * T, M + k * T)], fill=(200, 200, 200))
    for n, c in enumerate(COORDS, 1):
        col = 'ABCDEFGHIJK'.index(c[0]); row = int(c[1:]) - 1
        x, y = (col, row) if letter_is_column else (row, col)
        W.paste(tile(n), (M + x * T, M + y * T))
        d.rectangle([M + x * T + 2, M + y * T + 2, M + x * T + 58, M + y * T + 20], fill=(255, 255, 255))
        d.text((M + x * T + 4, M + y * T + 3), 'E%d %s' % (n, c), fill=(180, 0, 0), font=FONT_S)
    W.save(os.path.join(IMG, out))


def montages():
    # code crops, 2 columns
    crops = [Image.open(os.path.join(IMG, 'codes', 'ep%02d_code.jpg' % n)) for n in range(1, 24)]
    w, h = crops[0].size
    cols = 3; rows = (23 + cols - 1) // cols
    W = Image.new('RGB', (cols * (w + 60), rows * h), (255, 255, 255))
    d = ImageDraw.Draw(W)
    for i, c in enumerate(crops):
        x = (i % cols) * (w + 60); y = (i // cols) * h
        d.text((x + 6, y + h // 2 - 10), 'E%d' % (i + 1), fill=(0, 0, 0), font=FONT)
        W.paste(c, (x + 56, y))
    W.save(os.path.join(IMG, 'codes_montage.jpg'), quality=88)
    # flash boards in episode order
    cols = 6; rows = 4; t = 200
    W = Image.new('RGB', (cols * t, rows * t), (255, 255, 255))
    d = ImageDraw.Draw(W)
    for n in range(1, 24):
        x = ((n - 1) % cols) * t; y = ((n - 1) // cols) * t
        W.paste(tile(n).resize((t - 8, t - 8)), (x + 4, y + 4))
        d.rectangle([x + 6, y + 6, x + 80, y + 26], fill=(255, 255, 255))
        d.text((x + 8, y + 7), 'E%d %s' % (n, COORDS[n - 1]), fill=(180, 0, 0), font=FONT_S)
    W.convert('RGB').save(os.path.join(IMG, 'flash_montage.jpg'), quality=88)


def ocean_test(n_perm=100000, seed=7):
    """Map-consistency control.  For every flash board measure 'ocean-ness' =
    fraction of coloured (non-black) pixels that are blue-dominant (B > G + 8).
    If the decoded coordinates are right, ocean tiles should sit near the map border:
    Spearman correlation between ocean-ness and Chebyshev distance from the map centre (F6).
    Null: the same 23 tiles randomly re-assigned to the 23 coordinates."""
    oc = []
    for n in range(1, 24):
        a = np.asarray(tile(n), dtype=np.float32)
        col = a.max(2) > 30
        blue = (a[..., 2] > a[..., 1] + 8) & col
        oc.append(blue.sum() / max(col.sum(), 1))
    oc = np.array(oc)
    dist = np.array([max(abs('ABCDEFGHIJK'.index(c[0]) - 5), abs(int(c[1:]) - 6)) for c in COORDS], float)
    rank = lambda v: np.argsort(np.argsort(v)).astype(float)
    def rho(x, y):
        x = rank(x); y = rank(y); x -= x.mean(); y -= y.mean()
        return float((x * y).sum() / np.sqrt((x * x).sum() * (y * y).sum()))
    r0 = rho(oc, dist)
    rng = np.random.default_rng(seed)
    null = np.array([rho(rng.permutation(oc), dist) for _ in range(n_perm)])
    p = (np.sum(null >= r0) + 1) / (n_perm + 1)
    return oc, dist, r0, p, null


if __name__ == '__main__':
    build(True, 'map_s3_columns_letters.png')
    build(False, 'map_s3_rows_letters.png')
    montages()
    log = ['coordinates: ' + ' '.join('E%d=%s' % (i + 1, c) for i, c in enumerate(COORDS)),
           'all letters in A-K: %s' % all(c[0] in 'ABCDEFGHIJK' for c in COORDS),
           'all numbers in 1-11: %s' % all(1 <= int(c[1:]) <= 11 for c in COORDS),
           'distinct: %d of 23' % len(set(COORDS))]
    oc, dist, r0, p, null = ocean_test()
    log.append('ocean-ness per episode: ' + ' '.join('E%d=%.2f' % (i + 1, v) for i, v in enumerate(oc)))
    log.append('Chebyshev distance from F6: ' + ' '.join('E%d=%d' % (i + 1, v) for i, v in enumerate(dist)))
    log.append('Spearman rho(ocean-ness, distance from centre) = %.3f; permutation null (100000 shuffles of tiles '
               'over coordinates): mean %.3f, sd %.3f, max %.3f; one-sided p = %.2g' % (r0, null.mean(), null.std(), null.max(), p))
    open(os.path.join(HERE, '..', 'results', 'map_log.txt'), 'w').write('\n'.join(log) + '\n')
    print('\n'.join(log))
