"""Python port of douira's "Glyph line encoding" generator (src/khanacademy/glyph_line_encoding_ka.js).

encode(text)            -> absolute values per colour/glyph: mid level, end level, line type
render(state, W, H)     -> RGB numpy image (4x supersampled, box-filtered), same layout as the Reddit image
render_window(...)      -> render only some glyphs into a crop (used by the analysis-by-synthesis reader)
"""
import math
import numpy as np
from PIL import Image, ImageDraw

COLORS = [(255, 60, 0), (0, 119, 255), (255, 255, 0), (0, 222, 26)]
COLS = ['R', 'B', 'Y', 'G']
T = 5.0
XS, YS = 20, 25           # node spacing (xSize, ySize/4)
OX, OY = 20, 40           # translate(20, 40)
ROWH = 110                # ySize + lineSpacing
SS = 4


def char_values(text):
    return [max(32, min(96, ord(ch) & 0xFF)) - 32 for ch in text.upper()]


def encode(text):
    """state = dict(mid, end, typ) each a list per colour of per-glyph values"""
    v = char_values(text)
    while len(v) % 4:
        v.append(0)
    ng = len(v) // 4
    mid = [[0] * ng for _ in range(4)]
    end = [[0] * ng for _ in range(4)]
    typ = [[0] * ng for _ in range(4)]
    prev = [[i, i, i] for i in range(4)]
    for g in range(ng):
        for c in range(4):
            ch = v[4 * g + c]
            off = [(ch // 4) % 4, ch % 4, ch // 16]
            vals = [(prev[c][k] + off[k] + 1) % 4 for k in range(3)]
            mid[c][g], end[c][g], typ[c][g] = vals
            prev[c] = vals
    return {'mid': mid, 'end': end, 'typ': typ}


def decode(state):
    out = []
    ng = len(state['mid'][0])
    prev = [[i, i, i] for i in range(4)]
    for g in range(ng):
        for c in range(4):
            vals = [state['mid'][c][g], state['end'][c][g], state['typ'][c][g]]
            a, b, t = [(vals[k] - prev[c][k] - 1) % 4 for k in range(3)]
            out.append(chr(32 + 16 * t + 4 * a + b))
            prev[c] = vals
    return ''.join(out)


def layout(ng, width=1041):
    """(row, x_left, y_top, endpoints) per glyph, following drawGlyphs()"""
    maxX = width - 10
    pos = []
    x = y = 0
    for g in range(ng):
        gx, gy = x, y
        x += XS * 2
        ep = False
        if x + XS * 2 > maxX:
            y += ROWH
            x = 0
            ep = True
        if g == ng - 1:
            ep = True
        pos.append((gx + OX, gy + OY, ep))
    return pos


class Canvas:
    def __init__(self, x0, y0, w, h):
        self.x0, self.y0 = x0, y0
        self.im = Image.new('RGB', (int(round(w)) * SS, int(round(h)) * SS), (0, 0, 0))
        self.dr = ImageDraw.Draw(self.im)

    def _p(self, x, y):
        return ((x - self.x0) * SS, (y - self.y0) * SS)

    def line(self, x1, y1, x2, y2, w, col):
        self.dr.line([self._p(x1, y1), self._p(x2, y2)], fill=col, width=max(1, int(round(w * SS))))

    def point(self, x, y, w, col):
        cx, cy = self._p(x, y)
        r = w / 2 * SS
        self.dr.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)

    def result(self):
        w, h = self.im.size
        return np.array(self.im.resize((w // SS, h // SS), Image.BOX)).astype(np.float32)


def typed_line(cv, x1, y1, x2, y2, typ, color_factor, endpoint, col):
    cv.point(x1, y1, T * 2, col)
    if endpoint:
        cv.point(x2, y2, T * 2, col)
    dx, dy = x2 - x1, y2 - y1
    mag = math.hypot(dx, dy)
    if typ == 0:
        cv.line(x1, y1, x2, y2, T, col)
    elif typ == 1:
        nx, ny = dy / mag, -dx / mag
        o = T * 0.666
        cv.line(x1 + nx * o, y1 + ny * o, x2 + nx * o, y2 + ny * o, T * 0.5, col)
        cv.line(x1 - nx * o, y1 - ny * o, x2 - nx * o, y2 - ny * o, T * 0.5, col)
    elif typ == 2:
        n = math.ceil(mag / (T * 2.6))
        for i in range(n):
            sx, sy = x1 + dx * i / n, y1 + dy * i / n
            cv.line(sx, sy, sx + dx / n * 0.65, sy + dy / n * 0.65, T, col)
    elif typ == 3:
        n = math.ceil(mag / (T * 1.45))
        i = 0.5 if color_factor > 0.5 else 0.0
        while i < n:
            cv.point(x1 + dx * i / n, y1 + dy * i / n, T * 0.9, col)
            i += 1


def draw_glyph(cv, state, g, gx, gy, ep):
    items = []
    for c in range(4):
        start = state['end'][c][g - 1] if g > 0 else c
        items.append((state['typ'][c][g], c, start, state['mid'][c][g], state['end'][c][g]))
    items.sort(key=lambda it: it[0])          # stable sort by type, like Array.sort in V8
    for idx, (ty, c, s, m, e) in enumerate(items):
        cf = idx / 4
        col = COLORS[c]
        typed_line(cv, gx, gy + s * YS, gx + XS, gy + m * YS, ty, cf, ep, col)
        typed_line(cv, gx + XS, gy + m * YS, gx + 2 * XS, gy + e * YS, ty, cf, ep, col)


def render(state, W=1041, H=1136):
    ng = len(state['mid'][0])
    cv = Canvas(0, 0, W, H)
    for g, (gx, gy, ep) in enumerate(layout(ng, W)):
        draw_glyph(cv, state, g, gx, gy, ep)
    return cv.result()


def render_window(state, glyphs, pos, box):
    """draw the listed glyph indices (in order) into crop box=(x0,y0,x1,y1)"""
    x0, y0, x1, y1 = box
    cv = Canvas(x0, y0, x1 - x0, y1 - y0)
    for g in glyphs:
        gx, gy, ep = pos[g]
        draw_glyph(cv, state, g, gx, gy, ep)
    return cv.result()


if __name__ == '__main__':
    import sys
    text = open(sys.argv[1]).read().strip()
    st = encode(text)
    assert decode(st).rstrip() == text.upper()
    img = render(st)
    Image.fromarray(img.clip(0, 255).astype(np.uint8)).save(sys.argv[2])
    print('glyphs', len(st['mid'][0]))
