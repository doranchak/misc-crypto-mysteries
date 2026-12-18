# Use the overlay JPEG's runs of identical "blank MCU" frames as a known-plaintext probe of the bitmap bytes
# underneath them: inside such a run the JPEG word is known (= its neighbours), so observed - JPEG word = the
# bitmap byte (x256).  Score each hypothesis for the hidden lower half of the bottom line by how many frames in
# the hidden band are consistent with the flat-MCU code, and read off the hidden bitmap bytes directly.
import json, struct, numpy as np
from scipy.io import wavfile
sr, x = wavfile.read('src/HaGoodLuck.wav'); x = x.astype(int)
END = 21098
base = np.load('results/picture_637x430.npy')
d = json.load(open('results/glyph_lines.json'))
bms = {i: np.array(b, bool) for i, b in enumerate(d['bitmaps'])}
place = {0:1, 1:0, 2:0, 3:0, 4:0, 5:0, 6:0, 7:-1, 8:0, 9:-1, 10:2, 11:0, 12:-1, 13:0, 14:0, 15:-1, 16:0,
         17:0, 18:0, 19:0, 20:0, 21:0, 22:0, 23:0}
b17 = bms[17].copy(); b17[5:8, 4:7] = False; bms[24] = b17; place[24] = 0
b14 = bms[14].copy(); b14[4:7, 4:7] = True; bms[25] = b14; place[25] = 0
CLS = {'H':6,'U':11,'M':9,'B':18,'L':7,'E':1,'D':2,'P':12,'S':8,'I':17,'V':21,'R':0,'N':10,'X':20,'W':14,
       'Y':19,'Z':24,'A':3,'J':16,'F':25,'G':22,'T':5,'C':4,'K':23,'O':13,'Q':15}
X0 = [5,18,32,46,62,74,101,115,129,144,170,184,200,212,226,239,267,281,294,309,325,337]
def picture(text):
    p = base.copy(); p[420:] = False
    for x0, ch in zip(X0, text.replace(' ', '')):
        b = bms[CLS[ch]]; top = 414 + place[CLS[ch]]
        for r in range(b.shape[0]):
            if top + r >= 420: p[top + r, x0:x0 + b.shape[1]] |= b[r]
    return p
hdr = b'BM' + struct.pack('<IHHI', 860062, 0, 0, 62) + struct.pack('<IiiHHIIiiII', 40, 3185, 2150, 1, 1, 0, 860000, 3780, 3780, 0, 0) + bytes([0,0,0,0, 255,255,255,0])
def signal(p):
    big = np.repeat(np.repeat(p, 5, 0), 5, 1)
    sig = np.zeros(END, int); sig[:62] = np.array([b if b < 128 else b - 256 for b in hdr]) * 256
    for r in range((END - 62)//400 + 1):
        bits = np.zeros(3200, np.uint8); bits[:3185] = ~big[2149 - r]
        rb = np.packbits(bits).astype(int); rb[rb > 127] -= 256
        s0 = 62 + 400*r; n = min(400, END - s0)
        if n > 0: sig[s0:s0+n] = rb[:n] * 256
    return sig
std = '001010' * 4 + '0000' * 2
flat = []
for k in range(32):
    rb = std[k:] + std[:k]; b = [int(rb[i:i+8], 2) for i in range(0, 32, 8)]
    l, r = b[0] + 256*b[1], b[2] + 256*b[3]
    flat.append((l - 65536 if l > 32767 else l, r - 65536 if r > 32767 else r))
flat = np.array(flat)
def is_flat(XL, XR):
    e = np.abs(XL[:, None] - flat[None, :, 0]) + np.abs(XR[:, None] - flat[None, :, 1])
    return e.min(1) <= 10
# hidden band: native rows 420..425 -> file rows 20..49 ; glyph bytes 0..220
frames = np.array([62 + 400*r + b for r in range(20, 50) for b in range(0, 221)])
hyps = {
 'all white (no glyph bottoms)': None,
 'HUMBLE DEEP SILVER BUNDLE': 'HUMBLE DEEP SILVER BUNDLE',
 'HXMBLE DEEP SILVER BUNDLE': 'HXMBLE DEEP SILVER BUNDLE',
 'HUMBLE DEEP VILVER BUNDLE': 'HUMBLE DEEP VILVER BUNDLE',
 'HUMBLE DEEP SILSER BUNDLE': 'HUMBLE DEEP SILSER BUNDLE',
 'HUMBLE DEEP SILVER BXNDLE': 'HUMBLE DEEP SILVER BXNDLE',
}
res = {}
for name, text in hyps.items():
    p = base.copy(); p[420:] = False
    if text: p = picture(text)
    X = x[:END] - signal(p)[:, None]
    XL, XR = X[:, 0], X[:, 1]
    ok = is_flat(XL[frames], XR[frames])
    res[name] = int(ok.sum())
    print(f'{name:32s} frames in hidden band matching the flat-MCU code: {ok.sum()}')
json.dump(res, open('results/hidden_line_probe.json', 'w'), indent=1)
