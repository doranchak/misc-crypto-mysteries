"""Build ../index.html from report_template.html plus the JSON results.
Run after segment.py, strokes.py, stroke_kit.py and script_match.py."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
t = (HERE / 'report_template.html').read_text()
strokes = json.load(open(HERE / 'strokes.json'))
kit = json.load(open(HERE / 'stroke_kit.json'))
kit = {k: kit[k] for k in ('single_exact', 'single_with_punct', 'pairs_exact', 'pairs_with_punct')}
match = json.load(open(HERE / 'script_match.json'))
match['groups'] = {k: v for k, v in match['groups'].items() if k != 'G1a pin alone'}
for k, v in (('STROKES', strokes), ('KIT', kit), ('MATCH', match)):
    t = t.replace(f'/*__{k}__*/null', json.dumps(v, ensure_ascii=False, separators=(',', ':')))
assert '__STROKES__' not in t and '__KIT__' not in t and '__MATCH__' not in t
(HERE.parent / 'index.html').write_text(t)
print('wrote index.html', len(t), 'bytes')
