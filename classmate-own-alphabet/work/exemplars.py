"""Cut one exemplar crop per glyph code from the photo (boxes = my hand-measured coordinates) -> img/glyphs/<code>.png + contact sheet."""
import cv2, numpy as np, sys
B = {'A':(2905,840,2965,965),'B':(1675,1010,1752,1140),'C':(1245,1030,1310,1115),'D':(2995,840,3075,965),'E':(585,850,685,1000),
 'E2':(2710,1505,2765,1580),'F':(2583,1190,2640,1285),'G':(470,2190,615,2320),'H':(445,850,540,1000),'I':(2712,1190,2770,1285),
 'K':(3262,1520,3345,1608),'L':(832,1582,885,1665),'L2':(788,1325,855,1418),'M':(1090,1045,1176,1115),'N':(378,1055,420,1135),
 'N2':(1395,1165,1475,1275),'O':(1000,1035,1076,1115),'O2':(1165,1160,1245,1250),'R':(2750,840,2825,965),'S':(1870,830,1940,960),
 'T':(250,850,370,1000),'U':(1655,830,1795,960),'V':(2852,1008,2925,1105),'W':(578,1325,655,1418),'X':(1850,1470,1920,1590),
 'Y':(2372,2030,2458,2140),'q?':(2892,1660,2946,1730),'j?':(3336,1662,3390,1755),'1':(1198,600,1255,738),'3':(1958,1470,2020,1590),
 '4':(1380,600,1428,738),'5':(2950,555,3045,690),'6':(2012,2490,2082,2582),'.':(3142,625,3225,727),'"':(852,1695,898,1748),
 '*':(72,600,156,758),'…':(3125,2550,3205,2600)}
g = cv2.imread('src/user-supplied/whiteboard_original.jpg', 0).astype(np.float32)
tiles = []
for k, (x0, y0, x1, y1) in B.items():
    p = 40
    t = g[y0-p:y1+p, x0-p:x1+p]
    bg = cv2.GaussianBlur(cv2.dilate(t, np.ones((15, 15), np.uint8)), (0, 0), 12)
    n = np.clip(t/np.maximum(bg, 1), 0, 1); lo, hi = np.percentile(n, 1), np.percentile(n, 60)
    n = (np.clip((n-lo)/(hi-lo+1e-6), 0, 1)*255).astype(np.uint8)[p-8:-p+8, p-8:-p+8]
    fn = {'.':'dot','"':'quote','*':'bullet','…':'ellipsis','q?':'q','j?':'j'}.get(k, k)
    cv2.imwrite(f'img/glyphs/{fn}.png', n)
    s = cv2.resize(n, (90, 110)); s = cv2.copyMakeBorder(s, 16, 2, 2, 2, cv2.BORDER_CONSTANT, value=255)
    cv2.putText(s, k, (3, 13), cv2.FONT_HERSHEY_SIMPLEX, 0.45, 0, 1); tiles.append(s)
while len(tiles) % 13: tiles.append(np.full_like(tiles[0], 255))
rows = [np.hstack(tiles[i:i+13]) for i in range(0, len(tiles), 13)]
cv2.imwrite(sys.argv[1], np.vstack(rows))
