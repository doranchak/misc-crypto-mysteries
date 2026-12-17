"""Classify each native frame of the clock scene as 0 / 1 / 6 (6 = hand pointing down = separator),
then split into groups, and decode as in the YouTube comment by @iniurias:
in each 6-bit group drop one digit of the first equal adjacent pair (word 1: search from the left,
word 2: search from the right); the resulting 5-bit value indexes the Russian alphabet without Ё from 0."""
import sys, glob, os
import numpy as np
from PIL import Image
files = sorted(glob.glob(os.path.join(sys.argv[1], 'c_*.png')))
cx, cy = 640, 360
def ray(a, th, r0=40, r1=170):
    r = np.arange(r0, r1)
    xs = (cx + r*np.sin(np.radians(th))).astype(int); ys = (cy - r*np.cos(np.radians(th))).astype(int)
    return a[ys, xs].mean()
syms = []
for f in files:
    a = np.asarray(Image.open(f).convert('L'), dtype=np.float32)
    up, one, down = ray(a, 0), ray(a, 30), ray(a, 180)
    if max(up, one, down) < 40: syms.append('?'); continue
    if down > 100: syms.append('6')
    elif one > 100: syms.append('1')
    elif up > 100: syms.append('0')
    else: syms.append('?')
s = ''.join(syms)
print('raw frames:', s)
core = s.strip('?')
words = [w for w in core.split('666')]
groups = [gs for gs in ([g for g in w.split('6') if g] for w in words) if gs]
print('groups:', groups)
ALPH = 'АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ'
def drop(g, from_right):
    idx = range(len(g)-2, -1, -1) if from_right else range(len(g)-1)
    for i in idx:
        if g[i] == g[i+1]: return g[:i] + g[i+1:]
    return g
out = []
for wi, w in enumerate(groups):
    word = ''
    for g in w:
        if len(g) == 6: v = int(drop(g, from_right=(wi == 1)), 2)
        else: v = int(g, 2)
        word += ALPH[v] if len(g) == 6 else str(v)
    out.append(word)
print('decoded:', ' '.join(out))
