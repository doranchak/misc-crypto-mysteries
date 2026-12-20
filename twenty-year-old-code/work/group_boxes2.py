"""Split each detected text line into the transcribed letter groups using the k-1 widest gaps,
then check per-group letter counts against the transcription.
Usage: python3 -I work/group_boxes2.py (from report folder)"""
import json, re
lines = json.load(open('results/components_raw.json'))
tr = [re.findall(r'[A-Z]+', l) for l in open('results/transcription.txt').read().splitlines() if l.strip()]
out = []
bad = 0
for li, (comps, groups) in enumerate(zip(lines, tr)):
    comps = sorted(comps)
    # merge components that overlap horizontally (e.g. broken letters)
    merged = []
    for c in comps:
        if merged and c[0] < merged[-1][0] + merged[-1][2] - 5:
            m = merged[-1]
            x0, y0 = min(m[0], c[0]), min(m[1], c[1])
            x1, y1 = max(m[0] + m[2], c[0] + c[2]), max(m[1] + m[3], c[1] + c[3])
            merged[-1] = [x0, y0, x1 - x0, y1 - y0]
        else:
            merged.append(list(c))
    gaps = [(merged[i + 1][0] - (merged[i][0] + merged[i][2]), i) for i in range(len(merged) - 1)]
    k = len(groups)
    cut = sorted(i for g, i in sorted(gaps, reverse=True)[:k - 1])
    segs, start = [], 0
    for i in cut:
        segs.append(merged[start:i + 1]); start = i + 1
    segs.append(merged[start:])
    counts = [len(s) for s in segs]
    want = [len(g) for g in groups]
    gs = sorted(g for g, i in gaps)
    print(li + 1, 'letters', len(merged), 'want', sum(want), 'ok' if counts == want else f'MISMATCH {counts} vs {want}',
          'smallest split gap', min(g for g, i in gaps if i in cut), 'largest kept gap', max([g for g, i in gaps if i not in cut] or [0]))
    if counts != want: bad += 1
    for s, g in zip(segs, groups):
        x0 = min(c[0] for c in s); y0 = min(c[1] for c in s)
        x1 = max(c[0] + c[2] for c in s); y1 = max(c[1] + c[3] for c in s)
        out.append({'line': li + 1, 'group': g, 'box': [x0, y0, x1, y1]})
json.dump(out, open('results/group_boxes.json', 'w'))
print('groups', len(out), 'lines with mismatched letter counts:', bad)
