# T-03 motion-defined text: background dots scroll left 4 px/frame, letter dots scroll right 4 px/frame.
# Per pixel, count how often frame t+1 equals frame t shifted by +4 vs -4 columns.
import numpy as np, sys
from PIL import Image, ImageSequence
F = np.array([np.array(f.convert('L')) for f in ImageSequence.Iterator(Image.open(sys.argv[1]))]).astype(int)
T, H, W = F.shape
def match(dx):
    m = np.zeros((H, W))
    for t in range(T - 1):
        m += F[t + 1] == np.roll(F[t], dx, 1)
    return m / (T - 1)
right, left = match(4), match(-4)
img = np.clip((right - left + 1) / 2 * 255, 0, 255).astype(np.uint8)   # white = moves right (letters)
Image.fromarray(255 - img).resize((W * 5, H * 5), Image.NEAREST).save(sys.argv[2])
print('pixels moving right:', int((right > 0.9).sum()), 'left:', int((left > 0.9).sum()), 'of', H * W)
