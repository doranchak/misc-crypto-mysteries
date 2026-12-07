"""Small inline-SVG chart helpers for the report. Colours come from CSS variables (validated palette);
every mark carries a data-tip for the page's hover tooltip; text uses text tokens."""
import html, math
E = html.escape


def _n(x, d=1):
    if x is None:
        return '—'
    s = f'{x:,.{d}f}'
    return s.replace('-', '−')


def _pow(k):
    return {0: '1', 1: '10', 2: '100', 3: '1,000', 4: '10k', 5: '100k', 6: '1M', 7: '10M', 8: '100M', 9: '1B', 10: '10B'}.get(k, f'1e{k}')


def range_rows(rows, target, xlabel, title, width=760, lo=None, hi=None):
    """rows: list of (label, p05, median, p95, frac_le_target, kind) ; kind 'eng'|'fill'|'self'.
    Draws a p05–p95 bar with a median tick for each row, and a vertical line at target."""
    lab_w, pad_r, row_h, top = 300, 24, 30, 30
    vals = [v for r in rows for v in r[1:4]] + [target]
    lo = min(vals) if lo is None else lo
    hi = max(vals) if hi is None else hi
    span = hi - lo; lo -= span * 0.04; hi += span * 0.04
    pw = width - lab_w - pad_r
    X = lambda v: lab_w + (v - lo) / (hi - lo) * pw
    h = top + row_h * len(rows) + 40
    out = [f'<svg viewBox="0 0 {width} {h}" width="100%" role="img" aria-label="{E(title)}">']
    # grid
    step = 10 ** math.floor(math.log10((hi - lo) / 4)); step *= 2 if (hi - lo) / step > 10 else 1
    g = math.ceil(lo / step) * step
    while g <= hi:
        out.append(f'<line class="ax" x1="{X(g):.1f}" x2="{X(g):.1f}" y1="{top - 6}" y2="{h - 34}"/>'
                   f'<text x="{X(g):.1f}" y="{h - 20}" text-anchor="middle">{_n(g, 0)}</text>')
        g += step
    out.append(f'<text x="{lab_w + pw / 2:.0f}" y="{h - 4}" text-anchor="middle">{E(xlabel)}</text>')
    for i, (label, p05, med, p95, fr, kind) in enumerate(rows):
        y = top + i * row_h + row_h / 2
        col = {'eng': 'var(--series-1)', 'fill': 'var(--series-2)', 'self': 'var(--series-3)'}[kind]
        tip = f'{label}: middle 90% {_n(p05)} to {_n(p95)}, median {_n(med)}; {fr * 100:.1f}% score at or below the last 18'
        out.append(f'<text x="{lab_w - 8}" y="{y + 4:.1f}" text-anchor="end" class="rl">{E(label)}</text>')
        out.append(f'<rect class="hov" data-tip="{E(tip)}" x="{X(p05):.1f}" y="{y - 7:.1f}" width="{max(2, X(p95) - X(p05)):.1f}" height="14" rx="4" fill="{col}" opacity=".55"/>')
        out.append(f'<rect x="{X(med) - 1.5:.1f}" y="{y - 10:.1f}" width="3" height="20" rx="1.5" fill="var(--text)" pointer-events="none"/>')
    out.append(f'<line x1="{X(target):.1f}" x2="{X(target):.1f}" y1="{top - 14}" y2="{h - 34}" stroke="var(--bad)" stroke-width="2"/>'
               f'<text x="{X(target) + 4:.1f}" y="{top - 16}" class="lab">last 18 = {_n(target)}</text>')
    out.append('</svg>')
    return ''.join(out)


def log_bars(counts, highlight=None, xlabel='', ylabel='', title='', width=760, height=250, tipfmt=None, obs=None):
    """counts: list of (x_label, value). Log-scale vertical bars (value 0 drawn as an empty slot)."""
    left, right, top, bot = 64, 16, 22, 46
    pw, ph = width - left - right, height - top - bot
    n = len(counts); bw = pw / n
    mx = max(v for _, v in counts if v > 0)
    lmax = math.ceil(math.log10(mx))
    Y = lambda v: top + ph - (math.log10(v) + 0.3) / (lmax + 0.3) * ph if v > 0 else top + ph
    out = [f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{E(title)}">']
    for k in range(0, lmax + 1):
        y = Y(10 ** k)
        out.append(f'<line class="ax" x1="{left}" x2="{width - right}" y1="{y:.1f}" y2="{y:.1f}"/>'
                   f'<text x="{left - 6}" y="{y + 4:.1f}" text-anchor="end">{_pow(k)}</text>')
    for i, (lab, v) in enumerate(counts):
        x = left + i * bw
        hl = highlight is not None and highlight(lab, v)
        col = 'var(--series-2)' if hl else 'var(--series-1)'
        tip = tipfmt(lab, v) if tipfmt else f'{lab}: {v:,}'
        if v > 0:
            y = Y(v)
            out.append(f'<rect x="{x + 1:.1f}" y="{y:.1f}" width="{bw - 2:.1f}" height="{top + ph - y:.1f}" rx="3" fill="{col}" pointer-events="none"/>')
        out.append(f'<rect class="hov" data-tip="{E(tip)}" x="{x:.1f}" y="{top}" width="{bw:.1f}" height="{ph}" fill="transparent"/>')
        out.append(f'<text x="{x + bw / 2:.1f}" y="{top + ph + 14}" text-anchor="middle">{E(str(lab))}</text>')
    if obs is not None:
        i = [str(l) for l, _ in counts].index(str(obs[0]))
        x = left + i * bw + bw / 2
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top}" y2="{top + ph}" stroke="var(--bad)" stroke-width="2" stroke-dasharray="4 3"/>'
                   f'<text x="{x + 5:.1f}" y="{top + 10}" class="lab">{E(obs[1])}</text>')
    out.append(f'<text x="{left + pw / 2:.0f}" y="{height - 6}" text-anchor="middle">{E(xlabel)}</text>')
    out.append(f'<text x="12" y="{top + ph / 2:.0f}" text-anchor="middle" transform="rotate(-90 12 {top + ph / 2:.0f})">{E(ylabel)}</text>')
    out.append('</svg>')
    return ''.join(out)


def lines(series, xs, xlabel, ylabel, title, width=760, height=300, ylo=None, yhi=None):
    """series: list of (name, values (None allowed), css colour, dashed?). Direct labels at the right end, hover per point."""
    left, right, top, bot = 56, 210, 16, 44
    pw, ph = width - left - right, height - top - bot
    allv = [v for _, vs, _, _ in series for v in vs if v is not None]
    lo = min(allv) if ylo is None else ylo; hi = max(allv) if yhi is None else yhi
    X = lambda i: left + i / (len(xs) - 1) * pw
    Y = lambda v: top + ph - (v - lo) / (hi - lo) * ph
    out = [f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{E(title)}">']
    step = 20 if hi - lo > 80 else 10
    g = math.ceil(lo / step) * step
    while g <= hi:
        out.append(f'<line class="ax" x1="{left}" x2="{left + pw}" y1="{Y(g):.1f}" y2="{Y(g):.1f}"/><text x="{left - 6}" y="{Y(g) + 4:.1f}" text-anchor="end">{_n(g, 0)}</text>')
        g += step
    for i, x in enumerate(xs):
        out.append(f'<text x="{X(i):.1f}" y="{top + ph + 16}" text-anchor="middle">{E(str(x))}</text>')
    labels = []
    for name, vs, col, dash in series:
        pts = [(X(i), Y(v)) for i, v in enumerate(vs) if v is not None]
        d = ' '.join(f'{"M" if k == 0 else "L"}{x:.1f},{y:.1f}' for k, (x, y) in enumerate(pts))
        da = ' stroke-dasharray="6 4"' if dash else ''
        out.append(f'<path d="{d}" fill="none" stroke="{col}" stroke-width="2"{da}/>')
        for i, v in enumerate(vs):
            if v is None:
                continue
            out.append(f'<circle cx="{X(i):.1f}" cy="{Y(v):.1f}" r="4.5" fill="{col}" stroke="var(--surface)" stroke-width="2" pointer-events="none"/>'
                       f'<circle class="hov" data-tip="{E(name)} — {xs[i]} slips allowed: {_n(v)}" cx="{X(i):.1f}" cy="{Y(v):.1f}" r="11" fill="transparent"/>')
        if pts:
            labels.append([pts[-1][1], name, col])
    labels.sort()
    for k in range(1, len(labels)):
        if labels[k][0] - labels[k - 1][0] < 15:
            labels[k][0] = labels[k - 1][0] + 15
    for y, name, col in labels:
        out.append(f'<rect x="{left + pw + 10}" y="{y - 5:.1f}" width="10" height="10" rx="2" fill="{col}"/><text x="{left + pw + 25}" y="{y + 4:.1f}" class="rl">{E(name)}</text>')
    out.append(f'<text x="{left + pw / 2:.0f}" y="{height - 4}" text-anchor="middle">{E(xlabel)}</text>')
    out.append(f'<text x="12" y="{top + ph / 2:.0f}" text-anchor="middle" transform="rotate(-90 12 {top + ph / 2:.0f})">{E(ylabel)}</text>')
    out.append('</svg>')
    return ''.join(out)


def hbars(rows, xlabel, title, width=760, ref=None):
    """rows: (label, value, highlight?, tip). Horizontal bars measured from the minimum value (log10 likelihoods)."""
    lab_w, pad_r, row_h, top = 230, 70, 30, 10
    vals = [v for _, v, _, _ in rows]
    lo = math.floor(min(vals)) - 1; hi = math.ceil(max(vals)) + 0.5
    pw = width - lab_w - pad_r
    X = lambda v: lab_w + (v - lo) / (hi - lo) * pw
    h = top + row_h * len(rows) + 40
    out = [f'<svg viewBox="0 0 {width} {h}" width="100%" role="img" aria-label="{E(title)}">']
    for g in range(int(lo), int(hi) + 1, 2):
        out.append(f'<line class="ax" x1="{X(g):.1f}" x2="{X(g):.1f}" y1="{top}" y2="{h - 34}"/><text x="{X(g):.1f}" y="{h - 20}" text-anchor="middle">{_n(g, 0)}</text>')
    for i, (lab, v, hl, tip) in enumerate(rows):
        y = top + i * row_h + 6
        col = 'var(--series-2)' if hl else 'var(--series-1)'
        out.append(f'<text x="{lab_w - 8}" y="{y + 13:.1f}" text-anchor="end" class="rl">{E(lab)}</text>'
                   f'<rect x="{lab_w}" y="{y:.1f}" width="{X(v) - lab_w:.1f}" height="18" rx="4" fill="{col}" pointer-events="none"/>'
                   f'<rect class="hov" data-tip="{E(tip)}" x="{lab_w}" y="{y - 4:.1f}" width="{pw:.1f}" height="26" fill="transparent"/>'
                   f'<text x="{X(v) + 6:.1f}" y="{y + 13:.1f}" class="rl">{_n(v, 1)}</text>')
    out.append(f'<text x="{lab_w + pw / 2:.0f}" y="{h - 4}" text-anchor="middle">{E(xlabel)}</text></svg>')
    return ''.join(out)


def heat(matrix, labels, title, cell=22, special=None):
    """Sequential single-hue heat map of a square integer matrix (row-vs-row matches)."""
    n = len(matrix); left, top = 34, 30
    w = left + n * cell + 10; h = top + n * cell + 10
    mx = max(matrix[i][j] for i in range(n) for j in range(n) if i != j)
    out = [f'<svg viewBox="0 0 {w} {h}" width="{min(w, 600)}" role="img" aria-label="{E(title)}">']
    for i in range(n):
        out.append(f'<text x="{left - 4}" y="{top + i * cell + cell * 0.68:.1f}" text-anchor="end">{labels[i]}</text>')
        out.append(f'<text x="{left + i * cell + cell / 2:.1f}" y="{top - 6}" text-anchor="middle">{labels[i]}</text>')
        for j in range(n):
            if i == j:
                continue
            v = matrix[i][j]
            op = 0.06 + 0.94 * (v / mx) if v else 0.0
            tip = f'rows {labels[i]} and {labels[j]}: {v} column{"s" if v != 1 else ""} with the same symbol'
            stroke = ' stroke="var(--bad)" stroke-width="2"' if special and (i, j) in special else ''
            out.append(f'<rect class="hov" data-tip="{E(tip)}" x="{left + j * cell + 1}" y="{top + i * cell + 1}" width="{cell - 2}" height="{cell - 2}" rx="3" fill="var(--series-1)" fill-opacity="{op:.2f}"{stroke}/>')
            if v >= 2:
                out.append(f'<text x="{left + j * cell + cell / 2:.1f}" y="{top + i * cell + cell * 0.68:.1f}" text-anchor="middle" class="hv" pointer-events="none">{v}</text>')
    out.append('</svg>')
    return ''.join(out)


def row_bars(vals, title, width=760, height=210, seps=(8, 16)):
    """vals: list of (row, fraction or None, tip). Vertical bars per row, part separators."""
    left, right, top, bot = 44, 10, 14, 40
    pw, ph = width - left - right, height - top - bot
    n = len(vals); bw = pw / n
    out = [f'<svg viewBox="0 0 {width} {height}" width="100%" role="img" aria-label="{E(title)}">']
    for g in (0, 0.25, 0.5, 0.75, 1.0):
        y = top + ph - g * ph
        out.append(f'<line class="ax" x1="{left}" x2="{left + pw}" y1="{y:.1f}" y2="{y:.1f}"/><text x="{left - 5}" y="{y + 4:.1f}" text-anchor="end">{int(g * 100)}%</text>')
    for i, (r, v, tip, hl) in enumerate(vals):
        x = left + i * bw
        if v is not None:
            y = top + ph - v * ph
            out.append(f'<rect x="{x + 2:.1f}" y="{y:.1f}" width="{bw - 4:.1f}" height="{top + ph - y:.1f}" rx="3" fill="{"var(--series-2)" if hl else "var(--series-1)"}" pointer-events="none"/>')
        out.append(f'<rect class="hov" data-tip="{E(tip)}" x="{x:.1f}" y="{top}" width="{bw:.1f}" height="{ph}" fill="transparent"/>')
        out.append(f'<text x="{x + bw / 2:.1f}" y="{top + ph + 14}" text-anchor="middle">{r}</text>')
    for s in seps:
        x = left + s * bw
        out.append(f'<line x1="{x:.1f}" x2="{x:.1f}" y1="{top}" y2="{top + ph + 4}" stroke="var(--text-2)" stroke-dasharray="3 3"/>')
    out.append(f'<text x="{left + pw / 2:.0f}" y="{height - 4}" text-anchor="middle">row of the cipher (dashed lines: the three mailed parts)</text></svg>')
    return ''.join(out)
