"""Check the *other* Aloft shade design (u/cordalette's 2022 imgur photo): OCR each printed line and
locate the longest run of it inside the first 2 million digits of pi.
Usage: pi_design_check.py photo.jpg pi_digits.txt out.txt"""
import sys, subprocess, tempfile, os
from PIL import Image, ImageOps
im = ImageOps.autocontrast(Image.open(sys.argv[1]).convert('L'), cutoff=1)
im = im.resize((im.width * 2, im.height * 2), Image.LANCZOS)
with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
    im.save(f.name)
    txt = subprocess.run(['tesseract', f.name, '-', '--psm', '6', '-c', 'tessedit_char_whitelist=0123456789.'],
                         capture_output=True, text=True).stdout
    os.unlink(f.name)
D = open(sys.argv[2]).read()[:2000000]   # "31415..." (index 0 = the leading 3)
rows = []
for t in txt.split():
    s = t.replace('.', '')
    if len(s) < 20: continue
    best = None
    for k in range(12, len(s) + 1):
        hit = None
        for i in range(len(s) - k + 1):
            j = D.find(s[i:i + k])
            if j >= 0: hit = (k, i, j); break
        if not hit: break
        best = hit
    rows.append((len(s), best))
with open(sys.argv[3], 'w') as f:
    f.write('# per OCR line: digits read, longest run found in pi (run length, offset in line, pi index; index 0 = the leading 3)\n')
    for n, b in rows: f.write(f'{n}\t{b}\n')
long_runs = [b for n, b in rows if b and b[0] >= 40]
print(len(rows), 'lines;', len(long_runs), 'contain a pi run of >= 40 digits; max', max(b[0] for b in long_runs))
starts = sorted(b[2] - b[1] for b in long_runs)
print('line starts in pi (index):', starts[:12], '...')
