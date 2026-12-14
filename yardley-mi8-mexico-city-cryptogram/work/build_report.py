"""Build index.html from work/template.html + results/transcription.json + results/sprites.json.
Usage (from the folder): python -I work/build_report.py"""
import json
t = json.load(open('results/transcription.json', encoding='utf-8'))
sp = json.load(open('results/sprites.json'))
s = open('work/template.html', encoding='utf-8').read()
s = s.replace('__TRANSCRIPTION__', json.dumps(t, ensure_ascii=False)).replace('__SPRITES__', json.dumps(sp))
open('index.html', 'w', encoding='utf-8').write(s)
print('index.html', len(s), 'bytes')
