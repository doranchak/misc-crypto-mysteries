"""Read the blue Morse panel from the image: components -> dots/dashes, row-major."""
import cv2, numpy as np, json
img = cv2.imread('src/imgur/vtii12o.png')[:, :, ::-1].astype(int)
X0, Y0 = 100, 740
sub = img[Y0:1120, X0:820]
blue = (sub[:, :, 2] > 120) & (sub[:, :, 0] < 120)
n, lab, st, ce = cv2.connectedComponentsWithStats(blue.astype(np.uint8))
comps = [(int(st[i][0]) + X0, int(st[i][1]) + Y0, int(st[i][2]), int(st[i][3])) for i in range(1, n) if st[i][4] > 15]
ws = sorted(c[2] for c in comps)
print('widths', ws[:3], ws[-3:])
rows = {}
for c in comps:
    rows.setdefault(round((c[1] + c[3] / 2 - 765) / 19.4), []).append(c)
lines = []
for r in sorted(rows):
    cs = sorted(rows[r])
    lines.append(''.join('-' if c[2] > 20 else '.' for c in cs))
    print(r, len(cs), lines[-1])
json.dump({'lines': lines, 'comps': comps}, open('results/morse_components.json', 'w'))
