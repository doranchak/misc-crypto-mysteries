# Save LSB planes (per channel) and the diff map of the two images
import sys, numpy as np
from PIL import Image
A = np.array(Image.open(sys.argv[1]))
B = np.array(Image.open(sys.argv[2]))
out = sys.argv[3]
for name, X in (('zip', A), ('layer2', B)):
    for c in range(3):
        Image.fromarray(((X[:, :, c] & 1) * 255).astype(np.uint8)).save(f'{out}/lsb_{name}_ch{c}.png')
d = (A != B).any(2)
Image.fromarray((d * 255).astype(np.uint8)).save(f'{out}/diff_map.png')
# brightness histogram
g = A.max(2)
print('max-channel histogram (zip): <16', (g < 16).sum(), '16-127', ((g >= 16) & (g < 128)).sum(), '>=128', (g >= 128).sum(), '>=200', (g >= 200).sum(), '==255', (g == 255).sum())
print('grey? zip R==G==B', ((A[:, :, 0] == A[:, :, 1]) & (A[:, :, 1] == A[:, :, 2])).mean())
print('grey? layer2 R==G==B', ((B[:, :, 0] == B[:, :, 1]) & (B[:, :, 1] == B[:, :, 2])).mean())
