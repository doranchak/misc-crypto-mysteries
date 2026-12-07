"""Inline data/viz.json and the Z408 transcription into work/template.html -> index.html."""
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
viz = open('data/viz.json').read()
Z = json.load(open('../zodiac-z13-cipher/data/z408_z340_fontcodes.json'))
s = open('work/template.html').read()
s = s.replace('/*VIZ*/', viz).replace('/*Z408CT*/', json.dumps(Z['z408_cipher'])).replace('/*Z408PT*/', json.dumps(Z['z408_plain_as_enciphered']))
open('index.html', 'w').write(s)
print('index.html', len(s), 'bytes')
