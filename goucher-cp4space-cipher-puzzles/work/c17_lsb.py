"""Cipher 17 'Hallucinogen' (LSD = least significant digit).

The dark Chronophage photo hides a picture in its least significant bit: only ~8% of the
pixels are odd, and bit plane 0 shows six lines of Greek-looking text in a Times/Symbol face.
The 'Greek' is ordinary Latin text set in the Adobe Symbol font (a->alpha, f->phi, h->eta,
v->varpi, w->omega, x->xi, ...).  Mapped back to Latin letters it is an Atbash cipher
(A<->Z); undoing it gives the message with the password.

The Greek transcription of the LSB picture is in src/ct/17.txt (read by eye from
img/17_lsb.png; varpi = the omega with a bar on top).
Output: img/17_lsb.png, results/17_plain.txt
"""
import os, numpy as np
from PIL import Image
B = os.path.dirname(os.path.abspath(__file__)) + '/..'
a = np.array(Image.open(B + '/src/wayback/17_chronophage.png')).astype(int)
print('fraction of odd pixels: %.3f' % (a & 1).mean())
Image.fromarray(((a & 1) * 255).astype(np.uint8)).save(B + '/img/17_lsb.png')

# Adobe Symbol font: Latin key -> Greek glyph
SYM = dict(zip('abcdefghijklmnopqrstuvwxyz', 'αβχδεφγηιϕκλμνοπθρστυϖωξψζ'))
SYM.update(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'ΑΒΧΔΕΦΓΗΙϑΚΛΜΝΟΠΘΡΣΤΥςΩΞΨΖ'))
INV = {g: l for l, g in SYM.items()}
greek = open(B + '/src/ct/17.txt', encoding='utf-8').read()
latin = ''.join(INV.get(ch, ch) for ch in greek)
atbash = lambda s: ''.join(chr(155 - ord(c)) if c.isupper() else chr(219 - ord(c)) if c.islower() else c for c in s)
plain = atbash(' '.join(latin.split()))
print(latin)
print(plain)
open(B + '/results/17_plain.txt', 'w').write(
    'LSB plane (Symbol font) -> Latin:\n' + latin + '\nAtbash:\n' + plain + '\n')
