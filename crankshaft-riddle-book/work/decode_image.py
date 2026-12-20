# Decode the hidden 150x150 grayscale image in Chapter 8 of "The Riddle".
# letters (a=0..z=25) of chapter 8, index 7263..29762; pixel = (letter - key[j % 6]) mod 26, key = "aehiwe".
import sys, json
import numpy as np
from PIL import Image
S = json.load(open(sys.argv[1]))
txt = ''.join(s['text']+'\n' for s in S if s.get('size')==11.0 and s.get('font')=='TimesNewRomanPSMT' and 158<=s['page']<=185)
L = np.array([ord(c.lower())-97 for c in txt if c.isascii() and c.isalpha()])
print("chapter 8 letters:", len(L))
start, W, H = 7263, 150, 150
key = np.array([ord(c)-97 for c in "aehiwe"])
seg = L[start:start+W*H]
pix = (seg - key[np.arange(len(seg)) % 6]) % 26
img = pix.reshape(H, W)
np.save(sys.argv[2] + ".npy", img)
print("value histogram:", np.bincount(pix, minlength=26).tolist())
g = (np.clip(img, 0, 24) / 24 * 255).astype(np.uint8)
Image.fromarray(g).save(sys.argv[2] + "_1x.png")
Image.fromarray(g).resize((W*4, H*4), Image.NEAREST).save(sys.argv[2] + "_4x.png")
Image.fromarray(g).resize((W*4, H*4), Image.BICUBIC).save(sys.argv[2] + "_4x_smooth.png")
