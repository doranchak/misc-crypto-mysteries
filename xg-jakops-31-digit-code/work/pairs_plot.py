"""Plot the digit pairs as (x,y) points / polylines on a 10x10 grid, both pairings and both axis orders."""
import sys
from PIL import Image, ImageDraw
S = "3010283477292919182827789190318"
out = sys.argv[1]
C = 26; M = 20; W = 10 * C + 2 * M
panels = []
for off in (0, 1):
    s = S[off:]
    pairs = [(int(s[i]), int(s[i + 1])) for i in range(0, len(s) - 1, 2)]
    for swap in (False, True):
        pts = [(b, a) if swap else (a, b) for a, b in pairs]
        im = Image.new("RGB", (W, W + 24), "white"); d = ImageDraw.Draw(im)
        for g in range(11):
            d.line([(M + g * C, M), (M + g * C, M + 10 * C)], fill=(225, 225, 225))
            d.line([(M, M + g * C), (M + 10 * C, M + g * C)], fill=(225, 225, 225))
        P = [(M + x * C + C // 2, M + (9 - y) * C + C // 2) for x, y in pts]
        for i in range(len(P) - 1):
            d.line([P[i], P[i + 1]], fill=(120, 160, 255), width=1)
        for i, p in enumerate(P):
            d.ellipse([p[0] - 5, p[1] - 5, p[0] + 5, p[1] + 5], fill=(200, 30, 30))
        d.text((M, W), "offset %d, %s" % (off, "(2nd,1st)" if swap else "(1st,2nd)"), fill="black")
        panels.append(im)
big = Image.new("RGB", (W * 4, W + 24), "white")
for i, p in enumerate(panels):
    big.paste(p, (i * W, 0))
big.save(out)
