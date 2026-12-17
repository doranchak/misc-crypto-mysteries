# T-02 hybrid image: blur (= view from a distance) to reveal the low-frequency word; high-pass shows the decoy
import numpy as np, cv2, sys
im = cv2.imread(sys.argv[1], 0).astype(np.float32)
for s in [6, 10, 16]:
    lp = cv2.GaussianBlur(im, (0, 0), s)
    lp = cv2.normalize(lp, None, 0, 255, cv2.NORM_MINMAX)
    cv2.imwrite(f'{sys.argv[2]}_lowpass_s{s}.png', lp.astype(np.uint8))
hp = im - cv2.GaussianBlur(im, (0, 0), 4) + 128
cv2.imwrite(f'{sys.argv[2]}_highpass.png', np.clip(hp, 0, 255).astype(np.uint8))
small = cv2.resize(im, (120, 52), interpolation=cv2.INTER_AREA)
cv2.imwrite(f'{sys.argv[2]}_small.png', cv2.resize(cv2.normalize(small, None, 0, 255, cv2.NORM_MINMAX), (1200, 520), interpolation=cv2.INTER_CUBIC).astype(np.uint8))
