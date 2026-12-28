# Connected components of plate triangles (edge adjacency) and an ASCII dump of the plate map.
import sys, json, colorsys
from PIL import Image, ImageDraw
PL, GRID, OUT = sys.argv[1:4]
G = json.load(open(GRID)); y0, h, x0, s = G['y0'], G['h'], G['x0'], G['s']
P = lambda p, q: (x0 + p * s + q * s / 2, y0 + q * h)
cls = {(a, b, up): c for a, b, up, c in json.load(open(PL))}
def nbrs(t):
    a, b, up = t
    return [(a, b + 1, 0), (a, b, 0), (a + 1, b, 0)] if up else [(a, b - 1, 1), (a, b, 1), (a - 1, b, 1)]
comp = {}; n = 0
for t, c in cls.items():
    if c != 1 or t in comp: continue
    st = [t]; comp[t] = n
    while st:
        u = st.pop()
        for v in nbrs(u):
            if cls.get(v) == 1 and v not in comp:
                comp[v] = n; st.append(v)
    n += 1
print('components', n)
from collections import Counter
cnt = Counter(comp.values()); print(sorted(cnt.values(), reverse=True))
img = Image.new('RGB', (1160, 1170), (20, 20, 20)); d = ImageDraw.Draw(img)
for t, c in cls.items():
    a, b, up = t
    V = [(a, b + 1), (a + 1, b + 1), (a + 1, b)] if up else [(a, b), (a + 1, b), (a, b + 1)]
    if c == 1:
        k = comp[t]; r, g, bb = colorsys.hsv_to_rgb((k * 0.618) % 1, 0.6, 0.95)
        col = (int(r * 255), int(g * 255), int(bb * 255))
    else: col = (50, 50, 50)
    d.polygon([P(*v) for v in V], fill=col, outline=(90, 90, 90))
img.save(OUT)
