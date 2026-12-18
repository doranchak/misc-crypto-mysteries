import sys, numpy as np
from scipy.io import wavfile
fn = sys.argv[1]
sr, x = wavfile.read(fn)
print('sr', sr, 'shape', x.shape, x.dtype)
L = x[:,0].astype(float); R = x[:,1].astype(float)
print('dur', len(L)/sr)
for name, ch in [('L',L),('R',R),('L-R',L-R),('L+R',L+R)]:
    print(name, 'min', ch.min(), 'max', ch.max(), 'mean', round(ch.mean(),2), 'rms', round(np.sqrt((ch**2).mean()),2))
print('identical channels?', np.array_equal(x[:,0], x[:,1]))
print('corr L,R', np.corrcoef(L,R)[0,1])
# RMS envelope per 50 ms
w = sr//20
n = len(L)//w
env = np.sqrt((L[:n*w].reshape(n,w)**2).mean(1))
envR = np.sqrt((R[:n*w].reshape(n,w)**2).mean(1))
for i in range(n):
    print(f'{i*0.05:5.2f} {env[i]:8.0f} {envR[i]:8.0f} ' + '#'*int(min(80, env[i]/200)))
