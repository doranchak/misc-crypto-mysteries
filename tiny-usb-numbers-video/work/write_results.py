import json, sys
sys.path.insert(0, 'work')
from ocr_lib import parse
from chain import *
d = json.load(open('results/doc_crypto.json'))['lines']
pages = [[]]; meta = [[]]
for l in d:
    if l['text'] == 'SEP': pages.append([]); meta.append([])
    else: pages[-1].append(parse(l['text'])); meta[-1].append((l['votes'], l['total']))
# preview location
pv = [parse(x['d']) for x in json.load(open('results/preview_ocr.json'))]
flat = [(pi, li, ln) for pi, p in enumerate(pages) for li, ln in enumerate(p)]
for k, (pi, li, ln) in enumerate(flat):
    if ln == pv[0]:
        ok = all(flat[k + j][2] == pv[j] for j in range(len(pv)))
        print('preview frame = page %d lines %d-%d, all 19 lines identical: %s' % (pi + 1, li + 1, li + len(pv), ok))
with open('results/transcription.txt', 'w') as f:
    f.write('# u/Mrfriedk42 "I found a tiny USB" video (v.redd.it/60sum7mpe9p51), OCR transcription\n')
    f.write('# 7 pages (viewer labels 1/16 .. 7/16), one text line per row, numbers separated by spaces\n')
    for pi, p in enumerate(pages):
        f.write('\n== page %d/16 (%d lines, %d numbers) ==\n' % (pi + 1, len(p), sum(map(len, p))))
        for ln in p: f.write(' '.join(map(str, ln)) + '\n')
nums = [n for p in pages for ln in p for n in ln]
r = scheme_A_any(nums)
open('results/layers.txt', 'w').write('numbers: %d\n\nL2 base64 (case restored):\n%s\n\nL3 binary:\n%s\n\nL4 hex digits:\n%s\n\nL5 decimal ASCII:\n%s\n\nL6 Caesar text:\n%s\n\nplaintext (Caesar -5):\n%s\n' % (len(nums), r.get('L2', ''), r['L3'], r['L4'], r['L5'], r['L6'], r['plain']))
open('results/plaintext.txt', 'w').write(r['plain'] + '\n')
json.dump(dict(pages=pages, votes=meta), open('results/transcription.json', 'w'))
print('numbers', len(nums), 'min votes per line', min(v for m in meta for v, t in m), 'lines', sum(len(p) for p in pages))
