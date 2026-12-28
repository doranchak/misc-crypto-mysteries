import sys, numpy as np
from PIL import Image
im = np.asarray(Image.open(sys.argv[1]).convert('L')).astype(float)
# text region
x0,x1 = 160, 990
reg = im[:, x0:x1]
# local background normalize
from scipy.ndimage import uniform_filter
bg = uniform_filter(reg, 41)
ink = (bg - reg) > 40
prof = ink.sum(1)
from scipy.signal import find_peaks
sm = np.convolve(prof, np.ones(9)/9, mode='same')
pk,_ = find_peaks(sm, distance=25, height=15)
print(len(pk), list(pk))
