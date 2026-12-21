import sys, cv2, numpy as np, json
img = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
out = sys.argv[2]
bw = (img < 200).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(bw, 8)
p = 11.25
pts = []
for i in range(1, n):
    a = stats[i, cv2.CC_STAT_AREA]
    if a > 300: continue      # finder rings
    pts.append((cent[i][0], cent[i][1], a))
pts = np.array(pts)
offx = np.angle(np.exp(2j*np.pi*pts[:, 0]/p).mean()) / (2*np.pi) * p
offy = np.angle(np.exp(2j*np.pi*pts[:, 1]/p).mean()) / (2*np.pi) * p
cols = np.round((pts[:, 0] - offx)/p).astype(int); rows = np.round((pts[:, 1] - offy)/p).astype(int)
print('offsets', offx, offy, 'col range', cols.min(), cols.max(), 'row range', rows.min(), rows.max())
c0, r0 = cols.min(), rows.min()
N = max(cols.max()-c0, rows.max()-r0) + 1
# finder pattern occupies 7x7 at corners; data dots don't cover them
print('N', N)
grid = np.zeros((N, N), int)   # 0 none, 1 small, 2 big
for (x, y, a), c, r in zip(pts, cols, rows):
    v = 2 if a >= 30 else 1
    grid[r-r0, c-c0] = max(grid[r-r0, c-c0], v)
# finder patterns
def finder(r, c):
    for i in range(7):
        for j in range(7):
            ring = max(abs(i-3), abs(j-3))
            grid[r+i, c+j] = 3 if ring in (0, 1, 3) else 0
finder(0, 0); finder(0, N-7); finder(N-7, 0)
json.dump(grid.tolist(), open(out + '.json', 'w'))
for mode in ('all', 'big', 'small'):
    if mode == 'all': dark = grid > 0
    elif mode == 'big': dark = (grid == 2) | (grid == 3)
    else: dark = (grid == 1) | (grid == 3)
    m = 10; S = 8
    im = np.full(((N+2*m)*S, (N+2*m)*S), 255, np.uint8)
    for r in range(N):
        for c in range(N):
            if dark[r, c]: im[(r+m)*S:(r+m+1)*S, (c+m)*S:(c+m+1)*S] = 0
    cv2.imwrite(f'{out}_{mode}.png', im)
    v, _, _ = cv2.QRCodeDetector().detectAndDecode(im)
    print(mode, repr(v))
