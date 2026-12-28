"""Re-run the best blind (no fixed glyphs) restart from controls.json and save its key + decoded dictionary words."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0]] + sys.argv[1:3] + ['/dev/null']
import controls, transcription
res = json.load(open('results/controls.json'))
best = max((o for o in res if o['kind'] == 'real'), key=lambda o: o['score'])
real = [w.replace('L', 'c') for w in transcription.words()]
sc, mt, k = controls.anneal((real, best['seed']))
dec = []
for ln in transcription.LINES:
    dec.append([(controls.D.get(tuple(k[g] for g in w.replace('L', 'c'))) or (None, '?'))[1] for w in ln.split()])
json.dump({'seed': best['seed'], 'score': round(sc, 2), 'matched': mt, 'key': k, 'decoded': dec}, open('results/blind_best.json', 'w'), indent=1, ensure_ascii=False)
for d in dec: print(' '.join(d))
