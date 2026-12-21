import sys, cv2, numpy as np
img = cv2.imread(sys.argv[1], cv2.IMREAD_GRAYSCALE)
h, w = img.shape
bw = (img < 200).astype(np.uint8)
n, lab, stats, cent = cv2.connectedComponentsWithStats(bw, 8)
areas = stats[1:, cv2.CC_STAT_AREA]
print(n-1, 'components; area histogram:', np.histogram(areas, bins=[0,5,10,20,40,60,80,100,150,300,1000,100000]))
small = cent[1:][(areas >= 2) & (areas < 30)]
big = cent[1:][(areas >= 30) & (areas < 300)]
print('small', len(small), 'big', len(big))
xs = np.sort(np.concatenate([small[:, 0], big[:, 0]]))
# estimate pitch by histogram of x mod p
best = None
for p in np.arange(9.0, 13.0, 0.01):
    for_off = np.angle(np.exp(2j*np.pi*xs/p).mean())
    r = abs(np.exp(2j*np.pi*xs/p).mean())
    if best is None or r > best[0]: best = (r, p)
print('pitch x', best)
ys = np.concatenate([small[:, 1], big[:, 1]])
bestY = None
for p in np.arange(9.0, 13.0, 0.01):
    r = abs(np.exp(2j*np.pi*ys/p).mean())
    if bestY is None or r > bestY[0]: bestY = (r, p)
print('pitch y', bestY)
