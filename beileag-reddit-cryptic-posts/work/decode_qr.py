"""Decode the three QR-code image posts (The Mother, The Father, Origin) with OpenCV.
Run: /opt/homebrew/bin/python3.11 decode_qr.py"""
import cv2, os
HERE = os.path.dirname(os.path.abspath(__file__))
out = []
for title, f in [('The Mother', 'the_mother_ghscvqgrxi441.png'), ('The Father', 'the_father_8kgnv740yi441.png'), ('Origin', 'origin_82l3yhaxdt441.png')]:
    im = cv2.imread(os.path.join(HERE, '../img', f))
    im = cv2.resize(im, (600, 600), interpolation=cv2.INTER_AREA)   # 3000 px originals are too large for the detector
    val, pts, _ = cv2.QRCodeDetector().detectAndDecode(im)
    out.append('%-11s %s -> %s' % (title, f, val)); print(out[-1])
open(os.path.join(HERE, '../results/qr_decoded.txt'), 'w').write('\n'.join(out) + '\n')
