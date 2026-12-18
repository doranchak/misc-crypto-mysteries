# The first 21098 stereo frames carry a second file mixed on top of the bitmap: a JPEG imported as raw
# 16-bit little-endian stereo PCM.  Strip the (known) BMP signal, read the JPEG bytes approximately,
# and show that its run structure of blank 16x16 MCUs matches the recovered picture.
import json, struct, numpy as np
from scipy.io import wavfile
sr, x = wavfile.read('src/HaGoodLuck.wav'); x = x.astype(int)
END = 21098
pic = np.load('results/picture_637x430.npy')            # display orientation, True = black
# BMP: 62-byte header, 3185 x 2150 x 1 bpp (picture scaled x5), rows bottom-up, 400 bytes per row
hdr = b'BM' + struct.pack('<IHHI', 860062, 0, 0, 62) + struct.pack('<IiiHHIIiiII', 40, 3185, 2150, 1, 1, 0, 860000, 3780, 3780, 0, 0) + bytes([0,0,0,0, 255,255,255,0])
big = np.repeat(np.repeat(pic, 5, 0), 5, 1)              # 2150 x 3185
sig = np.zeros(END, int)
sig[:62] = np.array([b if b < 128 else b - 256 for b in hdr]) * 256
for r in range((END - 62)//400 + 1):
    bits = np.zeros(3200, np.uint8); bits[:3185] = ~big[2149 - r]       # 1 = white; padding bits = 0
    rb = np.packbits(bits).astype(int); rb[rb > 127] -= 256
    s0 = 62 + 400*r; n = min(400, END - s0)
    if n > 0: sig[s0:s0+n] = rb[:n] * 256
X = np.clip(x[:END] - sig[:, None], -32768, 32767) & 0xFFFF
by = np.stack([X[:,0] & 255, X[:,0] >> 8, X[:,1] & 255, X[:,1] >> 8], 1).reshape(-1).astype(np.uint8)
open('results/overlay_jpeg_approx.bin', 'wb').write(by.tobytes())
print('approximate JPEG bytes written:', len(by))
print('starts:', by[:24].tobytes().hex(' '), '... ends:', by[-6:].tobytes().hex(' '))
# runs of identical frames (a blank MCU codes to exactly 32 bits = one stereo frame)
XL, XR = X[:,0].astype(int), X[:,1].astype(int)
XL[XL > 32767] -= 65536; XR[XR > 32767] -= 65536
runs = []; i = 179
while i < END - 1:
    j = i
    while j + 1 < END and abs(XL[j+1] - XL[j]) <= 12 and abs(XR[j+1] - XR[j]) <= 12: j += 1
    if j - i + 1 >= 4: runs.append([int(i), int(j - i + 1)])
    i = j + 1
def predicted(p):
    H, W = p.shape; Hp, Wp = (H + 15)//16*16, (W + 15)//16*16
    q = np.zeros((Hp, Wp), bool); q[:H, :W] = p; q[H:, :W] = p[H-1]; q[:, W:] = q[:, W-1:W]
    blank = [not q[my*16:(my+1)*16, mx*16:(mx+1)*16].any() for my in range(Hp//16) for mx in range(Wp//16)]
    out = []; k = 0
    while k < len(blank):
        if blank[k]:
            m = k
            while m < len(blank) and blank[m]: m += 1
            if m - k >= 5: out.append([k, m - k])
            k = m
        else: k += 1
    return out
pd, pf = predicted(pic), predicted(pic[::-1])
print('observed identical-frame runs :', [r[1] for r in runs])
print('blank-MCU runs, display orient:', [r[1] for r in pd])
print('blank-MCU runs, file order    :', [r[1] for r in pf])
# bit pattern of a blank-MCU frame vs the standard-Huffman code for a flat MCU (Y: DC0 '00' + EOB '1010' x4, Cb/Cr: '00'+'00')
std = '001010' * 4 + '0000' * 2
best = None
for r0, rl in runs:
    for f in range(r0 + 1, r0 + rl - 1):
        for k in range(32):
            rb = std[k:] + std[:k]
            b = [int(rb[i:i+8], 2) for i in range(0, 32, 8)]
            tl, tr = b[0] + 256*b[1], b[2] + 256*b[3]
            ol, orr = int(X[f, 0]), int(X[f, 1])
            err = min(abs(tl - ol), 65536 - abs(tl - ol)) + min(abs(tr - orr), 65536 - abs(tr - orr))
            if best is None or err < best[0]: best = (err, f, k, bytes(b).hex(' '))
        if best[0] == 0: break
    if best[0] == 0: break
print('closest blank-MCU frame: frame', best[1], 'standard flat-MCU code rotated by', best[2], 'bits =', best[3], '(sample error', best[0], ')')
errs = []
for r0, rl in runs:
    for f in range(r0, r0 + rl):
        e = []
        for k in range(32):
            rb = std[k:] + std[:k]; b = [int(rb[i:i+8], 2) for i in range(0, 32, 8)]
            tl, tr = b[0] + 256*b[1], b[2] + 256*b[3]
            e.append(min(abs(tl - int(X[f,0])), 65536 - abs(tl - int(X[f,0]))) + min(abs(tr - int(X[f,1])), 65536 - abs(tr - int(X[f,1]))))
        errs.append(min(e))
errs = np.array(errs)
print('frames inside runs:', len(errs), ' fraction within +-8 of a rotated flat-MCU code:', round(float((errs <= 8).mean()), 3))
json.dump({'observed_runs': runs, 'pred_display': pd, 'pred_fileorder': pf, 'flat_mcu_example': best[3], 'rotation': best[2],
           'frac_runs_flat_code': float((errs <= 8).mean())}, open('results/overlay_runs.json', 'w'))
