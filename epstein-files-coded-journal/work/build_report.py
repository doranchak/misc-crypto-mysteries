"""Build ../index.html from trans/ (row pairs), read/ (readings), ref/ (DOJ typed text) and the
page data below.  Every reading is re-encoded and aligned with the transcribed rows (vread.slipdist).
usage: python3.11 build_report.py"""
import os, re, sys, html, json
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from railfence import encode, decode
from vread import slipdist, lets, wild_reading
from pagedata import DOCS, PAGES, DIFFS, NOTES, REDACT, NOCODE, SHOW_NAMES

E = html.escape
DATA = HERE

# ---------------------------------------------------------------- data loading
def parse_trans(bates):
    """-> header comment, list of (block_label or None, T, B)"""
    head, rows, cur, block = '', [], [], None
    for k, l in enumerate(open(f'{DATA}/trans/{bates}.txt')):
        l = l.rstrip('\n')
        if l.startswith('# ') or l.strip() == '#':
            if k == 0: head = l[2:]
            elif l.startswith('# block:'): block = l[8:].strip()
            continue
        if l.strip() == '':
            if cur: rows.append((block, cur[0], cur[1] if len(cur) > 1 else '')); cur = []; block = None
        else:
            cur.append(l.replace(' ', ''))
    if cur: rows.append((block, cur[0], cur[1] if len(cur) > 1 else ''))
    return head, rows

def readings(bates):
    return [l.rstrip('\n') for l in open(f'{DATA}/read/{bates}.txt') if l.strip()]

def redact(s):
    for a, b in REDACT: s = re.sub(a, b, s)
    return s

def render_reading(r):
    """[x] hidden/unreadable on the page, supplied;  {x} left out by the writer;  # unreadable"""
    out = []
    for tok in re.split(r'(«[^»]*»|\[[^\]]*\]|\{[^}]*\})', r):
        if tok.startswith('«'):
            out.append(E(tok[1:-1]) if SHOW_NAMES else '<span class="nw">[name withheld]</span>')
        elif tok.startswith('[') and tok.endswith(']'):
            out.append(f'<span class="sup" title="hidden or unreadable on the page; supplied from context">{E(tok[1:-1])}</span>')
        elif tok.startswith('{'):
            out.append(f'<span class="om" title="left out by the writer">{E(tok[1:-1])}</span>')
        else:
            out.append(E(tok).replace('#', '<span class="unk" title="unreadable">▒</span>'))
    return ''.join(out)

def has_names(rows):
    return any('«' in x['r'] for x in rows)

def mask_rows(T, B, r):
    """blank the row letters that spell a «withheld name» (via the slip-aware alignment)"""
    if SHOW_NAMES or '«' not in r: return T, B
    r2 = re.sub(r'\{[^}]*\}', '', r)
    r2 = re.sub(r'\[([^\]]*)\]', lambda m: '#' * len(re.sub(r'[^A-Za-z0-9]', '', m.group(1))), r2)
    spans, inside, n, cur = [], False, 0, []
    for c in r2:
        if c == '«': inside = True; cur = []; continue
        if c == '»': inside = False; spans.append(cur); continue
        if lets(c):
            if inside: cur.append(n)
            n += 1
    slipdist(lets(wild_reading(r)), lets(T), lets(B)); al = slipdist.align
    hide = [set(), set()]
    for sp in spans:
        for row in (0, 1):
            ix = [al[i][1] for i in sp if i in al and al[i][0] == row]
            if ix: hide[row].update(range(min(ix), max(ix) + 1))
    def apply(s, h):
        out, k = [], 0
        for c in s:
            if lets(c):
                out.append('■' if k in h else c); k += 1
            else: out.append(c)
        return ''.join(out)
    return apply(T, hide[0]), apply(B, hide[1])

# ---------------------------------------------------------------- checks
def page_rows(p):
    head, rows = parse_trans(p['bates'])
    reads = readings(p['bates'])
    assert len(rows) == len(reads), (p['bates'], len(rows), len(reads))
    out = []
    for (block, T, B), r in zip(rows, reads):
        d, ops = slipdist(lets(wild_reading(r)), lets(T), lets(B))
        mT, mB = mask_rows(T, B, r)
        out.append(dict(block=block, T=T, B=B, mT=mT, mB=mB, r=r, d=d, ops=ops))
    return head, out

def doj_cost(p_rows, diff):
    """cost of the DOJ wording, put into the same row, against the rows"""
    if not diff.get('alt'): return None
    row = p_rows[diff['row'] - 1]
    alt = row['r'].replace(diff['alt'][0], diff['alt'][1])
    assert alt != row['r'], ('alt not applied', diff)
    d, _ = slipdist(lets(wild_reading(alt)), lets(row['T']), lets(row['B']))
    return d

# ---------------------------------------------------------------- html pieces
def img_tags(p, rows):
    if has_names(rows) and not SHOW_NAMES:
        return ('<p class="small muted crop-note">Crop not shown: the coded rows on this page include names withheld in this report '
                f'(<a href="#names">why</a>). The scan is <a href="{DOCS[p["doc"]]["ia"]}#page={p["pdfp"]}">here</a>.</p>')
    out = []
    for f in p.get('imgs', []):
        out.append(f'<a href="images/{f}" target="_blank"><img loading="lazy" src="images/{f}" alt="enhanced crop of the coded rows, {p["bates"]}"></a>')
    return '<div class="crops">' + ''.join(out) + '</div>' if out else ''

def rows_table(p, rows):
    h = ['<table class="rows"><thead><tr><th>#</th><th>rows as written (top / bottom)</th><th>reading</th><th title="slip-aware distance between the re-encoded reading and the rows">check</th></tr></thead><tbody>']
    for k, x in enumerate(rows):
        if x['block']:
            h.append(f'<tr class="blk"><td colspan="4">{E(redact(x["block"]))}</td></tr>')
        T, B = x['mT'], x['mB']
        ops = x['ops'] if not (has_names([x]) and not SHOW_NAMES) else ['(details hidden: row with a withheld name)']
        chk = '<span class="ok">✓</span>' if x['d'] == 0 else f'<span class="sl" title="{E("; ".join(ops))}">{x["d"]}</span>'
        h.append(f'<tr class="rw" data-t="{E(T)}" data-b="{E(B)}"><td class="n">{k+1}</td>'
                 f'<td class="tb"><div>{E(T)}</div><div>{E(B)}</div></td><td class="rd">{render_reading(x["r"])}</td><td class="ck">{chk}</td></tr>')
    h.append('</tbody></table>')
    return ''.join(h)

def full_text(rows):
    paras, cur = [], []
    for x in rows:
        if x['block'] and cur: paras.append(cur); cur = []
        cur.append(render_reading(x['r']))
    if cur: paras.append(cur)
    return ''.join(f'<p>{" ".join(c)}</p>' for c in paras)

def doj_text(p):
    if not p.get('refs'): return '<p class="muted">(no typed DOJ text for this page)</p>'
    out = []
    for r in p['refs']:
        t = redact(open(f'{DATA}/ref/{r}.txt').read().strip())
        lab = p.get('reflabel') or r
        out.append(f'<div class="refsrc">typed page {E(lab)}</div><p>' + '<br>'.join(E(l) for l in t.split('\n')) + '</p>')
    return ''.join(out)

def page_section(p, rows, diffs):
    doc = DOCS[p['doc']]
    pdfurl = f'{doc["ia"]}#page={p["pdfp"]}'
    head = re.sub(r'^EFTA\d+\s*\(PDF [^)]*\),?\s*', '', parse_trans(p['bates'])[0])
    head = redact(head.replace("'#' = unreadable (watermark/blot)", '').strip(' .;,'))
    nd = sum(1 for x in rows if x['d'])
    s = [f'<section class="page" id="{p["bates"]}"><h3>{p["bates"]} <span class="muted small">PDF {p["doc"]} p.&nbsp;{p["pdfp"]} · '
         f'<a href="{pdfurl}">archive.org</a></span></h3>',
         f'<p class="small muted">{E(head)}</p>' if head else '',
         img_tags(p, rows),
         f'<p class="small muted">{p["dup"]}</p>' if p.get('dup') else '',
         '<details open><summary>Row pairs and readings '
         f'<span class="muted small">({len(rows)} pairs; {len(rows)-nd} re-encode exactly'
         + (f', {nd} with small differences, hover the number' if nd else '') + '; click a row to draw its zigzag)</span></summary>',
         rows_table(p, rows), '</details>',
         '<div class="two"><div><h4>Decoded text</h4>' + full_text(rows) + '</div><div><h4>DOJ typed text</h4>' + doj_text(p) + '</div></div>']
    notes = NOTES.get(p['bates'], [])
    if diffs or notes:
        s.append('<h4>Notes</h4><ul class="notes">')
        for d in diffs:
            s.append(f'<li><b>{d["kind"]}</b>: row {d["row"]}, code <q>{E(redact(d["cipher"]))}</q>, DOJ <q>{E(redact(d["doj"]))}</q>'
                     + (f' <span class="muted small">(DOJ wording re-encoded: {d["cost"]} difference{"s" if d["cost"] != 1 else ""} from the rows)</span>' if d.get('cost') is not None else '')
                     + (f'. {d["note"]}' if d.get('note') else '') + '</li>')
        for n in notes: s.append(f'<li>{n}</li>')
        s.append('</ul>')
    s.append('</section>')
    return ''.join(s)

# ---------------------------------------------------------------- build
def build():
    pages_html, diff_rows, stats = {}, [], dict(pages=0, rows=0, exact=0)
    for p in PAGES:
        head, rows = page_rows(p)
        diffs = [dict(d) for d in DIFFS if d['bates'] == p['bates']]
        for d in diffs:
            d['cost'] = doj_cost(rows, d); d['rowd'] = rows[d['row'] - 1]['d']
            if d['doj'] and not d['doj'].startswith('(') and 'withheld' not in d['doj']:
                refs = ' '.join(open(f'{DATA}/ref/{r}.txt').read() for r in p.get('refs', []))
                assert re.sub(r'[^a-z]', '', d['doj'].lower().replace('[', '').replace(']', '')) in re.sub(r'[^a-z]', '', refs.lower().replace('[', '').replace(']', '')), ('DOJ phrase not in ref', d)
            diff_rows.append((p, d))
        pages_html.setdefault(p['doc'], []).append(page_section(p, rows, diffs))
        stats['pages'] += 1; stats['rows'] += len(rows); stats['exact'] += sum(1 for x in rows if x['d'] == 0)
    tpl = open(f'{HERE}/report_template.html').read()
    # documents table
    dt = ['<table><thead><tr><th>Document</th><th>pages</th><th>what it is</th><th>coded pages</th><th>links</th></tr></thead><tbody>']
    for k, d in DOCS.items():
        cp = [p['bates'] for p in PAGES if p['doc'] == k]
        cps = ', '.join(f'<a href="#{b}">{b[-3:] if b.startswith("EFTA0273") else b[-6:]}</a>' for b in cp) if cp else '&mdash;'
        ds = f'Data Set {d["ds"]}' if d['ds'] else ''
        links = f'<a href="{d["ia_item"]}">archive.org</a>' + (f' · <a href="{d["doj"]}">justice.gov</a>' if d['doj'] else '')
        dt.append(f'<tr class="{d["kind"]}"><td><b>{k}</b><br><span class="small muted">{ds}</span></td><td>{d["pages"]}</td><td>{d["desc"]}</td><td class="small">{cps}</td>'
                  f'<td class="small">{links}</td></tr>')
    dt.append('</tbody></table>')
    # discrepancy table
    st = ['<table class="diffs"><thead><tr><th>page / row</th><th>the code says</th><th>DOJ typed text</th><th>kind</th><th title="slip-aware distance from the rows: the reading / the DOJ wording">check</th></tr></thead><tbody>']
    for p, d in diff_rows:
        c = f'{d["rowd"]} / {d["cost"]}' if d.get('cost') is not None else ''
        st.append(f'<tr><td><a href="#{p["bates"]}">{p["bates"][4:]}</a> / {d["row"]}</td><td>{E(redact(d["cipher"]))}</td><td>{E(redact(d["doj"]))}</td><td class="small">{d["kind"]}</td><td class="small">{c}</td></tr>')
    st.append('</tbody></table>')
    body = ''.join(f'<h3 class="doch" id="doc-{k}">{k} <span class="muted small">{DOCS[k]["pages"]} pages · <a href="{DOCS[k]["ia"]}">PDF</a></span></h3>' + ''.join(v) for k, v in pages_html.items())
    toc_pages = ''.join(f'<li><a href="#doc-{k}">{k}</a>: ' + ', '.join(f'<a href="#{p["bates"]}">p.{p["pdfp"]}</a>' for p in PAGES if p['doc'] == k) + '</li>' for k in pages_html)
    out = (tpl.replace('{{DOCS}}', ''.join(dt)).replace('{{DIFFS}}', ''.join(st)).replace('{{PAGES}}', body)
              .replace('{{TOCPAGES}}', toc_pages).replace('{{NOCODE}}', NOCODE)
              .replace('{{NPAGES}}', str(stats['pages'])).replace('{{NROWS}}', str(stats['rows']))
              .replace('{{NEXACT}}', str(stats['exact'])).replace('{{NDOCS}}', str(len(pages_html))))
    assert '{{' not in out, re.findall(r'\{\{\w+\}\}', out)
    open(f'{HERE}/../index.html', 'w').write(out)
    print('pages', stats, 'diffs', len(diff_rows))

if __name__ == '__main__':
    build()
