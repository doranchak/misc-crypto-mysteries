"""Turn grouped OCR lines into a transcription: for every physical line, the cycle index of the
first and last visible digit, the digits themselves (read from the 454-digit cycle), a line fit
y = a + b*x for overlays, and the shift to the next line.
Usage: build_transcription.py lines_raw.json cycle.txt min_words out.json out.txt"""
import json, sys
L = json.load(open(sys.argv[1])); M = open(sys.argv[2]).read().strip(); P = len(M)
minw = int(sys.argv[3]); MM = M * 4
rows = []
for l in L:
    ws = l['words']
    if len(ws) < minw: continue
    # robust start: index at x=0 (median), first word start, last word end
    first = min(ws, key=lambda w: w['left']); last = max(ws, key=lambda w: w['xr'])
    s = first['off']; e = last['off'] + len(last['text']) - 1
    n = (e - s) % P + 1
    xs = [w['left'] + w['width'] / 2 for w in ws]; ys = [w['yc'] for w in ws]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    vx = sum((x - mx) ** 2 for x in xs)
    b = sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / vx if vx else 0.0
    a = my - b * mx
    cws = sorted(w['cw'] for w in ws)
    rows.append(dict(start=s, n=n, text=MM[s:s + n], x0=first['left'], x1=last['xr'],
                     a=round(a, 1), b=round(b, 4), cw=round(cws[len(cws) // 2], 2),
                     ham=sum(w['ham'] for w in ws), words=len(ws)))
# merge fragments of one physical line that OCR grouping split (disjoint x ranges, same y, same index track)
merged = True
while merged:
    merged = False
    for i in range(len(rows)):
        for j in range(len(rows)):
            if i == j: continue
            A, B = rows[i], rows[j]           # A left part, B right part
            if A['x1'] > B['x0'] + 60: continue
            xj = (A['x1'] + B['x0']) / 2
            if abs((A['a'] + A['b'] * xj) - (B['a'] + B['b'] * xj)) > 30: continue
            ia = A['start'] + (xj - A['x0']) / A['cw']; ib = B['start'] + (xj - B['x0']) / B['cw']
            d = (ia - ib) % P; d = min(d, P - d)
            if d > 3: continue
            n = (B['start'] + B['n'] - 1 - A['start']) % P + 1
            A.update(n=n, text=MM[A['start']:A['start'] + n], x1=B['x1'], ham=A['ham'] + B['ham'], words=A['words'] + B['words'])
            rows.pop(j); merged = True; break
        if merged: break
rows.sort(key=lambda r: r['a'] + r['b'] * 1500)
for i in range(len(rows) - 1):
    # shift measured at the middle of the image using each line's own index-at-x
    def idx_at(r, x): return r['start'] + (x - r['x0']) / r['cw']
    x = 1500
    d = (idx_at(rows[i + 1], x) - idx_at(rows[i], x)) % P
    rows[i]['shift_to_next'] = round(d)
json.dump(rows, open(sys.argv[4], 'w'), indent=0)
with open(sys.argv[5], 'w') as f:
    f.write('# line  y@x=0  start  ndigits  shift_to_next  text (digits fully read left to right)\n')
    for i, r in enumerate(rows):
        f.write(f"{i:3d} {r['a']:7.1f} {r['start']:4d} {r['n']:4d} {str(r.get('shift_to_next','')):>4} {r['text']}\n")
print(len(rows), 'lines')
