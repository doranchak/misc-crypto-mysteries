# Background-normalised, contrast-stretched copy of the scan for easier reading.
import os, cv2, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
src = os.path.join(HERE, '..', 'img', '6LfCC2M.jpg')
im = cv2.imread(src, 0).astype(np.float32)
bg = cv2.medianBlur(cv2.imread(src, 0), 31).astype(np.float32)
norm = np.clip(im / (bg + 1) * 255, 0, 255)
# darken ink: gamma on the normalised image
out = 255 * (norm / 255) ** 2.2
out = cv2.resize(out.astype(np.uint8), None, fx=1.5, fy=1.5, interpolation=cv2.INTER_CUBIC)
cv2.imwrite(os.path.join(HERE, '..', 'img', 'letter_p1_enhanced.png'), out)
print(out.shape)
