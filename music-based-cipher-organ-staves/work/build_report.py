"""Build ../index.html from template.html + the original ciphertext MusicXML (embedded verbatim)."""
import os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
xml = open(os.path.join(root, 'src', 'ciphertext.musicxml')).read()
assert '</script' not in xml.lower()
t = open(os.path.join(here, 'template.html')).read()
open(os.path.join(root, 'index.html'), 'w').write(t.replace('%%CIPHERXML%%', xml))
print('wrote index.html', len(t) + len(xml))
