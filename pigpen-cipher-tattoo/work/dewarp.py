import sys, numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates
src, outpre = sys.argv[1], sys.argv[2]
lines = {
 1: [(160,225),(250,215),(520,165),(820,115),(1110,70),(1400,50),(1600,50),(1810,65),(2020,90),(2390,150),(2700,215),(2800,235)],
 2: [(140,280),(250,270),(450,250),(600,235),(830,210),(1075,180),(1315,170),(1575,165),(1775,185),(2050,205),(2250,232),(2450,270),(2665,335),(2800,370)],
 3: [(0,390),(155,385),(490,350),(770,315),(1035,280),(1340,270),(1580,270),(1840,285),(2020,305),(2345,365),(2600,430),(2780,470)],
 4: [(40,530),(180,525),(615,485),(985,465),(1175,465),(1430,465),(1710,465),(1965,490),(2195,520),(2510,575),(2780,620)],
}
a = np.asarray(Image.open(src).convert('L'), dtype=float)
H = 150
for k, pts in lines.items():
    xs = np.array([p[0] for p in pts], float); ys = np.array([p[1] for p in pts], float)
    X = np.arange(xs[0], xs[-1])
    Yc = np.interp(X, xs, ys)
    dy = np.arange(-H//2, H//2)
    gx = np.tile(X, (len(dy), 1)); gy = Yc[None, :] + dy[:, None]
    out = map_coordinates(a, [gy, gx], order=1, cval=255)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(f'{outpre}{k}.png')
    print(k, out.shape)
