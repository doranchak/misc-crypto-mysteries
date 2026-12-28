"""Split u/YefimShifrin's two transcript comments into pages 01-21.
Usage: python3.11 -I work/parse_transcript.py  (run from the report folder)
Writes results/transcript_op.json : {page: raw text}
"""
import json, re
d = json.load(open('src/reddit/thread.json'))
txt = ''
for c in d['comments']:
    if c['body'] and c['body'].startswith('TRANSCRIPTS Part'):
        txt += '\n' + c['body']
pages = {}
cur = None
for line in txt.split('\n'):
    s = line.strip()
    if re.fullmatch(r'\d\d', s):
        cur = s; pages[cur] = []; continue
    if s.startswith('TRANSCRIPTS'):
        continue
    if cur:
        pages[cur].append(line.rstrip())
out = {k: '\n'.join(v).strip('\n') for k, v in pages.items()}
json.dump(out, open('results/transcript_op.json', 'w'), indent=1)
print(sorted(out), sum(len(v) for v in out.values()))
