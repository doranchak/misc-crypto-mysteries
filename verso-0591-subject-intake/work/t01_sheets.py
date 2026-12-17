# T-01 RECTO: two random 4x4-px-cell sheets; mirror sheet B left-right and XOR (or stack) with sheet A
import sys, numpy as np
from PIL import Image
A = np.array(Image.open(sys.argv[1])).astype(int); B = np.array(Image.open(sys.argv[2])).astype(int)
for name, BB in [('plain', B), ('fliplr', B[:, ::-1]), ('flipud', B[::-1]), ('rot180', B[::-1, ::-1])]:
    Image.fromarray((255 - (A != BB) * 255).astype(np.uint8)).save(f'{sys.argv[3]}_xor_{name}.png')
    Image.fromarray(np.minimum(A, BB).astype(np.uint8)).save(f'{sys.argv[3]}_overlay_{name}.png')
    print(name, 'fraction of differing pixels', round(float((A != BB).mean()), 4))
