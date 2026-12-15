"""Small inline-SVG chart helpers (hairline grid, 2px lines, <=24px bars with 4px rounded data ends,
<title> tooltips on every mark)."""
from html import escape
S1, S2, S3 = '#257de0', '#f47230', '#00b894'
GRID = 'var(--grid)'; TXT = 'var(--text)'; TXT2 = 'var(--text-2)'

def _bar_v(x, y0, w, h, color, tip):
    # vertical bar from baseline y0 upward height h, rounded top
    r = min(4, w / 2, h) if h > 0 else 0
    y1 = y0 - h
    d = f'M{x:.1f},{y0:.1f} L{x:.1f},{y1 + r:.1f} Q{x:.1f},{y1:.1f} {x + r:.1f},{y1:.1f} L{x + w - r:.1f},{y1:.1f} Q{x + w:.1f},{y1:.1f} {x + w:.1f},{y1 + r:.1f} L{x + w:.1f},{y0:.1f} Z'
    return f'<path d="{d}" fill="{color}"><title>{escape(tip)}</title></path>'

def _bar_h(x0, y, w, h, color, tip):
    r = min(4, h / 2, w) if w > 0 else 0
    x1 = x0 + w
    d = f'M{x0:.1f},{y:.1f} L{x1 - r:.1f},{y:.1f} Q{x1:.1f},{y:.1f} {x1:.1f},{y + r:.1f} L{x1:.1f},{y + h - r:.1f} Q{x1:.1f},{y + h:.1f} {x1 - r:.1f},{y + h:.1f} L{x0:.1f},{y + h:.1f} Z'
    return f'<path d="{d}" fill="{color}"><title>{escape(tip)}</title></path>'

def nice_ticks(vmax, n=4):
    import math
    if vmax <= 0: return [0, 1]
    raw = vmax / n; mag = 10 ** math.floor(math.log10(raw))
    step = min((m * mag for m in (1, 2, 2.5, 5, 10) if m * mag >= raw), default=raw)
    t = []; v = 0
    while v <= vmax + 1e-9: t.append(round(v, 10)); v += step
    if t[-1] < vmax: t.append(round(v, 10))
    return t

def fmt(v):
    return f'{v:,.0f}' if abs(v) >= 10 or float(v).is_integer() else f'{v:.2f}'.rstrip('0').rstrip('.')

def legend(items):
    return '<div class="legend">' + ''.join(f'<span><i style="background:{c}"></i>{escape(n)}</span>' for n, c in items) + '</div>'

def grouped_bars(cats, series, ylabel='', width=660, height=270, label_series=0):
    ml, mr, mt, mb = 46, 10, 14, 46
    pw, ph = width - ml - mr, height - mt - mb
    vmax = max(max(v) for _, v, _ in series)
    ticks = nice_ticks(vmax); top = ticks[-1]
    out = [f'<svg viewBox="0 0 {width} {height}" class="chart" role="img">']
    for t in ticks:
        y = mt + ph - ph * t / top
        out.append(f'<line x1="{ml}" x2="{ml + pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{ml - 6}" y="{y + 4:.1f}" text-anchor="end" class="tk">{fmt(t)}</text>')
    band = pw / len(cats); ns = len(series); bw = min(24, (band * 0.7 - 2 * (ns - 1)) / ns)
    for i, cat in enumerate(cats):
        gx = ml + band * i + (band - (ns * bw + 2 * (ns - 1))) / 2
        for j, (name, vals, col) in enumerate(series):
            v = vals[i]; h = ph * v / top
            out.append(_bar_v(gx + j * (bw + 2), mt + ph, bw, h, col, f'{cat} — {name}: {fmt(v)}'))
            if j == label_series:
                out.append(f'<text x="{gx + j * (bw + 2) + bw / 2:.1f}" y="{mt + ph - h - 4:.1f}" text-anchor="middle" class="vl">{fmt(v)}</text>')
        lines = cat.split('\n')
        for k, ln in enumerate(lines):
            out.append(f'<text x="{ml + band * i + band / 2:.1f}" y="{mt + ph + 15 + 12 * k:.1f}" text-anchor="middle" class="tk">{escape(ln)}</text>')
    if ylabel:
        out.append(f'<text x="12" y="{mt + ph / 2:.1f}" transform="rotate(-90 12 {mt + ph / 2:.1f})" text-anchor="middle" class="tk">{escape(ylabel)}</text>')
    out.append(f'<line x1="{ml}" x2="{ml + pw}" y1="{mt + ph}" y2="{mt + ph}" stroke="{TXT2}" stroke-width="1"/>')
    out.append('</svg>')
    return legend([(n, c) for n, _, c in series]) + ''.join(out)

def hbars(rows, xmax=None, refs=(), width=660, label_w=290, bar_h=16, gap=7, xlabel=''):
    """rows: (label, value, color, tip). refs: (value, label) vertical reference lines."""
    mt, mb = (24 if refs else 8), 34
    height = mt + mb + len(rows) * (bar_h + gap)
    pw = width - label_w - 40
    xmax = xmax or max(v for _, v, _, _ in rows)
    ticks = nice_ticks(xmax); top = ticks[-1]
    out = [f'<svg viewBox="0 0 {width} {height}" class="chart" role="img">']
    for t in ticks:
        x = label_w + pw * t / top
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{mt}" y2="{height - mb}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{x:.1f}" y="{height - mb + 14}" text-anchor="middle" class="tk">{fmt(t)}</text>')
    for i, (lab, v, col, tip) in enumerate(rows):
        y = mt + i * (bar_h + gap)
        out.append(f'<text x="{label_w - 8}" y="{y + bar_h - 4}" text-anchor="end" class="tl">{escape(lab)}</text>')
        out.append(_bar_h(label_w, y, pw * v / top, bar_h, col, tip))
        out.append(f'<text x="{label_w + pw * v / top + 5:.1f}" y="{y + bar_h - 4}" class="vl">{fmt(v)}</text>')
    for v, lab in refs:
        x = label_w + pw * v / top
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{mt - 4}" y2="{height - mb}" stroke="{TXT2}" stroke-width="1.5" stroke-dasharray="0"/>')
        out.append(f'<text x="{x + 4:.1f}" y="{mt - 10}" class="tk">{escape(lab)}</text>')
    if xlabel:
        out.append(f'<text x="{label_w + pw / 2:.1f}" y="{height - 2}" text-anchor="middle" class="tk">{escape(xlabel)}</text>')
    out.append('</svg>')
    return ''.join(out)

def lines(xs, series, marks=(), width=680, height=260, ylabel='', xlabel=''):
    """series: (name, values, color, dashed?). marks: (x, label) annotations."""
    ml, mr, mt, mb = 44, 14, 14, 38
    pw, ph = width - ml - mr, height - mt - mb
    vmax = max(max(v) for _, v, _, _ in series); ticks = nice_ticks(vmax); top = ticks[-1]
    x0, x1 = xs[0], xs[-1]
    X = lambda x: ml + pw * (x - x0) / (x1 - x0); Y = lambda v: mt + ph - ph * v / top
    out = [f'<svg viewBox="0 0 {width} {height}" class="chart" role="img">']
    for t in ticks:
        out.append(f'<line x1="{ml}" x2="{ml + pw}" y1="{Y(t):.1f}" y2="{Y(t):.1f}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{ml - 6}" y="{Y(t) + 4:.1f}" text-anchor="end" class="tk">{fmt(t)}</text>')
    for xt in nice_ticks(x1, 6):
        if xt < x0 or xt > x1: continue
        out.append(f'<text x="{X(xt):.1f}" y="{mt + ph + 15}" text-anchor="middle" class="tk">{fmt(xt)}</text>')
    for name, vals, col, dash in series:
        pts = ' '.join(f'{X(x):.1f},{Y(v):.1f}' for x, v in zip(xs, vals))
        out.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"{" stroke-dasharray=" + chr(34) + "5 4" + chr(34) if dash else ""}/>')
    # hover targets: one invisible column per x with all series values
    bw = pw / max(1, len(xs) - 1)
    for i, x in enumerate(xs):
        tip = f'{xlabel or "x"} {x}: ' + '; '.join(f'{n} {fmt(v[i])}' for n, v, _, _ in series)
        out.append(f'<rect x="{X(x) - bw / 2:.1f}" y="{mt}" width="{bw:.1f}" height="{ph}" fill="transparent"><title>{escape(tip)}</title></rect>')
    for x, lab in marks:
        i = xs.index(x); v = series[0][1][i]
        out.append(f'<circle cx="{X(x):.1f}" cy="{Y(v):.1f}" r="4.5" fill="{series[0][2]}" stroke="var(--bg)" stroke-width="2"/>')
        out.append(f'<text x="{X(x) + 7:.1f}" y="{Y(v) - 6:.1f}" class="vl">{escape(lab)}</text>')
    out.append(f'<line x1="{ml}" x2="{ml + pw}" y1="{mt + ph}" y2="{mt + ph}" stroke="{TXT2}" stroke-width="1"/>')
    if xlabel: out.append(f'<text x="{ml + pw / 2:.1f}" y="{height - 4}" text-anchor="middle" class="tk">{escape(xlabel)}</text>')
    if ylabel: out.append(f'<text x="12" y="{mt + ph / 2:.1f}" transform="rotate(-90 12 {mt + ph / 2:.1f})" text-anchor="middle" class="tk">{escape(ylabel)}</text>')
    out.append('</svg>')
    return legend([(n, c) for n, _, c, _ in series]) + ''.join(out)

def dotstrips(groups, xmin, xmax, refs=(), width=660, label_w=230, row_h=34, xlabel=''):
    """groups: (label, [values], real_value or None, color)."""
    mt, mb = (24 if refs else 6), 36
    height = mt + mb + len(groups) * row_h
    pw = width - label_w - 20
    X = lambda v: label_w + pw * (v - xmin) / (xmax - xmin)
    out = [f'<svg viewBox="0 0 {width} {height}" class="chart" role="img">']
    t = xmin
    import math
    step = 0.1
    v = math.ceil(xmin / step) * step
    while v <= xmax + 1e-9:
        out.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{mt}" y2="{height - mb}" stroke="{GRID}" stroke-width="1"/>')
        out.append(f'<text x="{X(v):.1f}" y="{height - mb + 14}" text-anchor="middle" class="tk">{v:.1f}</text>')
        v += step
    for i, (lab, vals, real, col) in enumerate(groups):
        y = mt + i * row_h + row_h / 2
        out.append(f'<text x="{label_w - 8}" y="{y + 4:.1f}" text-anchor="end" class="tl">{escape(lab)}</text>')
        for k, val in enumerate(vals):
            jitter = ((k * 37) % 11 - 5) * 1.1
            out.append(f'<circle cx="{X(val):.1f}" cy="{y + jitter:.1f}" r="4" fill="{col}" fill-opacity="0.55" stroke="var(--bg)" stroke-width="1"><title>{escape(lab)}: {val:.3f}</title></circle>')
        if real is not None:
            out.append(f'<path d="M{X(real):.1f},{y + 6:.1f} l6,-10 h-12 Z" fill="{TXT}"><title>{escape(lab)} — real Z340: {real:.3f}</title></path>')
            out.append(f'<text x="{X(real) + 10:.1f}" y="{y + 5:.1f}" class="vl">Z340 {real:.2f}</text>')
    for v, lab in refs:
        out.append(f'<line x1="{X(v):.1f}" x2="{X(v):.1f}" y1="{mt}" y2="{height - mb}" stroke="{S2}" stroke-width="2"/>')
        out.append(f'<text x="{X(v) - 4:.1f}" y="{mt - 10}" text-anchor="end" class="tk">{escape(lab)}</text>')
    if xlabel: out.append(f'<text x="{label_w + pw / 2:.1f}" y="{height - 2}" text-anchor="middle" class="tk">{escape(xlabel)}</text>')
    out.append('</svg>')
    return ''.join(out)
