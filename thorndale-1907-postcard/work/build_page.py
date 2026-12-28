# Inject the transcription, crop list and blind-solve results into the page template.
import json
T = json.load(open('results/transcription.json'))
for l in T['lines']:
    for t in l['tokens']:
        t.pop('kind_note', None)
data = {'glyphs': T['glyphs'], 'lines': T['lines']}
crops = json.load(open('results/glyph_crops.json'))
blind = json.load(open('results/blind_solve.json'))
brev = json.load(open('results/blind_solve_reversed.json'))
slim = lambda b: {k: b[k] for k in ('best_score', 'agree', 'n_types', 'truth_score', 'runs')}
html = open('work/page_template.html').read()
html = (html.replace('__DATA__', json.dumps(data, ensure_ascii=False, separators=(',', ':')))
            .replace('__CROPS__', json.dumps(crops, separators=(',', ':')))
            .replace('__BLINDREV__', json.dumps(slim(brev), separators=(',', ':')))
            .replace('__BLIND__', json.dumps(slim(blind), separators=(',', ':'))))
open('index.html', 'w').write(html)
print(len(html), 'bytes')
