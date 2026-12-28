"""Decode the real-photo transcription with the Czech homophonic key (work2/key_cs.json).
Prints one line per manuscript line: plain decode, then glyph=letter pairs with -v."""
import json, os, sys
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
key = json.load(open(HERE + '/work2/key_cs.json'))
inv = {g: l for l, gs in key.items() for g in gs}
gl = json.load(open(HERE + '/results2/glyphs2.json'))
missing = sorted({x[0] for v in gl.values() for x in v} - set(inv))
if missing: print('UNKEYED', missing)
out = {}
for k, v in gl.items():
    s = ''.join(inv.get(x[0], '?') if len(inv.get(x[0], '?')) == 1 else '(ch)' for x in v)
    out[k] = [inv.get(x[0], '?') for x in v]
    print(f'{k:4s} {s}')
    if '-v' in sys.argv: print('     ' + ' '.join(f'{i+1}:{x[0]}={inv.get(x[0], "?")}' for i, x in enumerate(v)))
json.dump(out, open(HERE + '/results2/decoded_letters.json', 'w'))
