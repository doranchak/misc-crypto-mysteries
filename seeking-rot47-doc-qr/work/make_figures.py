# Figures for the report: enhanced doc image, zoomed QR, decoded QR, model vs observed, grid overlay data
import sys, json
from PIL import Image, ImageOps
import numpy as np
img = np.array(Image.open('src/gdoc/image1.png'))[..., :3].astype(float)
# 1. whole doc image brightened (gamma) so the hidden patch shows
b = np.clip((img / 255.0) ** 0.35 * 255, 0, 255).astype('uint8')
Image.fromarray(b).save('img/doc_image_brightened.jpg', quality=88)
Image.fromarray(img.astype('uint8')).save('img/doc_image.jpg', quality=88)
# 2. zoomed QR region, levels 0..3 stretched to 0..255
X0, Y0, X1, Y1 = 440, 172, 518, 256
Z = 8
c = np.clip(img[Y0:Y1, X0:X1, 0] / 3.0, 0, 1) * 255
Image.fromarray(c.astype('uint8')).resize(((X1 - X0) * Z, (Y1 - Y0) * Z), Image.NEAREST).save('img/qr_observed_zoom.png')
# 3. decoded matrix, clean
g = np.load('results/decoded_matrix.npy')
clean = np.kron(np.pad(1 - g, 4, constant_values=1), np.ones((12, 12))) * 255
Image.fromarray(clean.astype('uint8')).save('img/qr_decoded_clean.png')
# 4. model prediction (decoded matrix through fitted PSF) at the same zoom
pred = np.load('results/decoded_pred.npy')      # region rows 172..256, cols 438..518
pr = pred[:, 2:80]                               # align to cols 440..518
p = np.clip(np.round(pr) / 3.0, 0, 1) * 255
Image.fromarray(p.astype('uint8')).resize(((X1 - X0) * Z, (Y1 - Y0) * Z), Image.NEAREST).save('img/qr_model_zoom.png')
print('figures written')
