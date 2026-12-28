# Build index.html from the template and the transcription JSON.
import json, os
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.join(here, '..')
tpl = open(os.path.join(here, 'report_template.html'), encoding='utf-8').read()
T = json.load(open(os.path.join(root, 'results', 'transcription.json'), encoding='utf-8'))
out = tpl.replace('/*TRANSCRIPTION*/null', json.dumps(T, ensure_ascii=False))
open(os.path.join(root, 'index.html'), 'w', encoding='utf-8').write(out)
print('index.html', len(out), 'bytes')
