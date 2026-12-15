"""'Forest or trees?' (eb70yb): find data appended after the JPEG end-of-image marker (a 7z archive).
Run: /opt/homebrew/bin/python3.11 carve_forest_7z.py [--extract OUTDIR]
With --extract the carved archive is written to OUTDIR/forest_appended.7z (open with `7z x`, no password).
The repo keeps only a copy of Vici.rtf with the personal-name metadata redacted (src/forest_7z/Vici_redacted.rtf)."""
import os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
# The repo copy in img/ is trimmed at the JPEG end marker (privacy: the archive's RTF
# metadata holds a personal name). Download the original from https://i.redd.it/4nb91iikzv441.jpg
# (986,209 bytes) and pass its path with --jpeg PATH to carve the appended 7z.
jpeg = sys.argv[sys.argv.index('--jpeg') + 1] if '--jpeg' in sys.argv else os.path.join(HERE, '../img/forest_or_trees_4nb91iikzv441.jpg')
b = open(jpeg, 'rb').read()
eoi = [m.start() for m in re.finditer(b'\xff\xd9', b)]
sig = b.find(b"7z\xbc\xaf\x27\x1c")
lines = ['file size %d bytes' % len(b),
         'FFD9 (EOI) markers at %s' % eoi,
         '7z signature at offset %d (right after the first EOI at %d)' % (sig, eoi[0]),
         'appended archive = %d bytes' % (len(b) - sig)]
print('\n'.join(lines))
open(os.path.join(HERE, '../results/forest_carve.txt'), 'w').write('\n'.join(lines) + '\n')
if '--extract' in sys.argv:
    out = sys.argv[sys.argv.index('--extract') + 1]
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, 'forest_appended.7z'), 'wb').write(b[sig:])
