"""Decode the transcription with work/key.json; write results/decoded.json (per line: glyph words, sound spellings)."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from load import load
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
key = {k: v for k, v in json.load(open(os.path.join(HERE, 'key.json'))).items() if not k.startswith('_')}
GLOSS = json.load(open(os.path.join(HERE, 'gloss.json')))
out = []
for nm, t in load(merge_line1=True):
    words = []; cur = []
    for g in t + ['G']:
        if g == 'G':
            if cur: words.append(cur)
            cur = []
        else: cur.append(g)
    sounds = ['-'.join(key[g]['sound'] for g in w) for w in words]
    out.append(dict(line=nm, glyph_words=words, sounds=sounds, gloss=GLOSS[nm]))
json.dump(out, open(os.path.join(ROOT, 'results', 'decoded.json'), 'w'), indent=1, ensure_ascii=False)
for o in out:
    assert len(o['gloss']) == len(o['sounds']), o['line']
print('lines', len(out), 'words', sum(len(o['sounds']) for o in out))
