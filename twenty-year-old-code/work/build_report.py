"""Build index.html from work/report_template.html + results data.
Usage (from report folder): python3 -I work/build_report.py"""
import json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda *p: os.path.join(ROOT, *p)
lines = [l for l in open(J('results', 'transcription.txt')).read().splitlines() if l.strip()]
triples = json.load(open(J('results', 'triples.json')))
boxes = json.load(open(J('results', 'group_boxes_pct.json')))
op_words = open(J('results', 'plaintext_op.txt')).read().split()
# repeated block: triples whose (page,line,word) occurs twice
from collections import Counter
cnt = Counter((t['page'], t['line'], t['word']) for t in triples)
repeat = [i for i, t in enumerate(triples) if cnt[(t['page'], t['line'], t['word'])] > 1]
assert len(boxes) == 126 and len(triples) == 42 and len(op_words) == 42
data = dict(lines=lines, triples=triples, boxes=boxes, repeat=repeat, op_words=op_words)
html = open(J('work', 'report_template.html')).read().replace('__DATA__', json.dumps(data, separators=(',', ':')))
open(J('index.html'), 'w').write(html)
print('wrote index.html', len(html), 'bytes; repeat idx', repeat)
