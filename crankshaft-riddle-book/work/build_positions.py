# Map each of the 22,500 image letters to (PDF page, printed page, line on page) for the visualizer.
# usage: python -I build_positions.py spans.json out.js
import sys, json, re
S = json.load(open(sys.argv[1]))
pn = {}
for s in S:
    if s.get('size') == 10.0 and s['bbox'][1] > 530 and re.fullmatch(r'\d+', s.get('text', '').strip()):
        pn[s['page']] = int(s['text'])
body = [s for s in S if s.get('size') == 11.0 and s.get('font') == 'TimesNewRomanPSMT' and 158 <= s['page'] <= 185]
n = 0; lines = []; lastkey = None; lineno = {}
for s in body:
    k = (s['page'], round(s['bbox'][1]))
    if k != lastkey:
        lineno[s['page']] = lineno.get(s['page'], 0) + 1
        lastkey = k
        newline = True
    else:
        newline = False
    cnt = sum(1 for c in s['text'] if c.isascii() and c.isalpha())
    if cnt and n + cnt > 7263:
        idx = max(n - 7263, 0)
        if newline or not lines:
            lines.append([idx, s['page'], pn.get(s['page'], 0), lineno[s['page']]])
    n += cnt
assert n == 29763, n
with open(sys.argv[2], 'w') as f:
    f.write("// [first image-letter index, PDF page, printed page, line on page] for every text line of the hidden picture\n")
    f.write("const CH8_LINES = " + json.dumps(lines, separators=(',', ':')) + ";\n")
print("lines:", len(lines), "first:", lines[:2], "last:", lines[-1])
