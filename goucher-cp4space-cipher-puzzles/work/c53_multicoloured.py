"""Cipher 53: the blue channel sampled at even (row, col) pixels shows a Latin text (Carmina Burana,
'Fortune plango vulnera': 'In Fortunae solio sederam elatus, prosperitatis vario flore ...')."""
import os, numpy as np
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
a = np.array(Image.open(B+'/src/cp4space/img/53_multicoloured.png').convert('RGB')).astype(int)
Image.fromarray(a[0::2, 0::2, 2].astype(np.uint8)).resize((512, 512), Image.NEAREST).save(B+'/img/53_blue_even_pixels.png')
