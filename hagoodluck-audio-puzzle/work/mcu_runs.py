# Compare runs of identical "blank MCU" codewords in the overlay JPEG with the blank-MCU runs predicted
# from the recovered picture (637x430, 16x16 MCUs) in both vertical orientations.
import sys, numpy as np
from PIL import Image
obs = np.load('results/overlay_bytes_obs.npy').reshape(-1, 4)
XL = obs[:, 0] + 256*obs[:, 1]; XR = obs[:, 2] + 256*obs[:, 3]
start = (715 + 3)//4   # first full frame after SOS header
runs = []; i = start
while i < len(XL) - 1:
    j = i
    while j + 1 < len(XL) and abs(XL[j+1] - XL[j]) <= 10 and abs(XR[j+1] - XR[j]) <= 10: j += 1
    if j - i + 1 >= 4: runs.append((i, j - i + 1))
    i = j + 1
print('observed identical-frame runs (frame, length):', len(runs))
print([r[1] for r in runs])
img = np.array(Image.open(sys.argv[1])) == 0
pic = img[:, :637]
def predicted(p):
    H, W = p.shape
    Hp, Wp = (H + 15)//16*16, (W + 15)//16*16
    q = np.zeros((Hp, Wp), bool); q[:H, :W] = p
    # JPEG pads by replicating the edge pixels
    q[H:, :W] = p[H-1]; q[:, W:] = q[:, W-1:W]
    blank = []
    for my in range(Hp//16):
        for mx in range(Wp//16):
            blank.append(not q[my*16:(my+1)*16, mx*16:(mx+1)*16].any())
    runs = []; k = 0
    while k < len(blank):
        if blank[k]:
            m = k
            while m < len(blank) and blank[m]: m += 1
            if m - k - 1 >= 4: runs.append(m - k - 1)
            k = m
        else: k += 1
    return runs
for name, p in [('display (flipped)', pic), ('file order (raw)', pic[::-1])]:
    print(name, predicted(p))
