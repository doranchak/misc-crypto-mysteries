# Negative test: re-encode the recovered 637x430 picture with libjpeg (Pillow), standard Huffman tables,
# 4:2:0, IJG quality 93-95, and compare the entropy-coded bytes with the overlay JPEG bytes read from the audio.
import io, numpy as np
from PIL import Image
obs = np.fromfile('results/overlay_jpeg_approx.bin', dtype=np.uint8).astype(int)
pic = np.load('results/picture_637x430.npy')
def encode(arr, **kw):
    im = Image.fromarray(np.where(arr, 0, 255).astype(np.uint8)).convert('RGB')
    b = io.BytesIO(); im.save(b, 'JPEG', **kw); return b.getvalue()
def sos_end(data):
    i = data.find(b'\xff\xda'); return i + 2 + data[i+2]*256 + data[i+3]
for orient, arr in [('display', pic), ('file order', pic[::-1])]:
    for q in [93, 94, 95]:
        enc = encode(arr, quality=q, subsampling=2)
        e0 = sos_end(enc); n = 2000
        a = np.frombuffer(enc[e0:e0+n], dtype=np.uint8).astype(int); b = obs[715:715+n]
        dd = np.minimum(np.abs(a - b) % 256, 256 - np.abs(a - b) % 256)
        print(f'{orient:10s} q{q}: re-encoded size {len(enc):6d} (overlay JPEG 84392); first {n} entropy bytes within +-3: {np.mean(dd<=3):.3f}')
# libjpeg-turbo cjpeg with the three DCT methods (if installed)
import shutil, subprocess, tempfile, os
if shutil.which('cjpeg'):
    td = tempfile.mkdtemp()
    Image.fromarray(np.where(pic, 0, 255).astype(np.uint8)).convert('RGB').save(os.path.join(td, 'pic.ppm'))
    for dct in ['int', 'fast', 'float']:
        out = os.path.join(td, f're_{dct}.jpg')
        subprocess.run(['cjpeg', '-quality', '94', '-sample', '2x2,1x1,1x1', '-dct', dct, '-outfile', out, os.path.join(td, 'pic.ppm')], check=True)
        enc = open(out, 'rb').read(); e0 = sos_end(enc)
        a = np.frombuffer(enc[e0:], dtype=np.uint8).astype(int); n = min(len(a), len(obs) - 715)
        dd = np.minimum(np.abs(a[:n] - obs[715:715+n]) % 256, 256 - np.abs(a[:n] - obs[715:715+n]) % 256)
        print(f'cjpeg -dct {dct:5s}: size {len(enc)} (header {e0}, overlay header 715), first entropy byte off by >4 at {int(np.argmax(dd > 4))}')
