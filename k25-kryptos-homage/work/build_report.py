"""Build index.html from work/template.html, injecting the transcription data."""
import json, os
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
t = open(os.path.join(here, 'template.html'), encoding='utf-8').read()
ct = ''.join(open(os.path.join(root, 'results/ciphertext_810.txt')).read().split())
col = ''.join(open(os.path.join(root, 'results/colour_classes.txt')).read().split())
lines = json.load(open(os.path.join(root, 'results/morse_components.json')))['lines']
assert len(ct) == 810 and len(col) == 810
t = t.replace('@@CT@@', ct).replace('@@COL@@', col).replace('@@MORSE@@', json.dumps(lines))
open(os.path.join(root, 'index.html'), 'w', encoding='utf-8').write(t)
print('index.html', len(t), 'bytes')
