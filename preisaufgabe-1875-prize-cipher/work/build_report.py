"""Build ../index.html from results/*.json (run: python3 -I build_report.py)."""
import os, sys, json, html
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cipher import CT, KEY, A, beaufort
ROOT = os.path.join(HERE, '..'); RES = os.path.join(ROOT, 'results')
sol = json.load(open(os.path.join(RES, 'solution.json')))
cal = json.load(open(os.path.join(RES, 'calibration.json')))
crib = json.load(open(os.path.join(RES, 'crib_drag.json')))
ex = json.load(open(os.path.join(RES, 'examples.json')))
st = json.load(open(os.path.join(RES, 'stats.json')))
esc = html.escape
PT = sol['plaintext_as_printed']; INT = sol['intended_plaintext']
slip_idx = {s['index'] for s in sol['slips']}

# ---------- alignment grid (14 columns) ----------
def grid():
    rows = []
    for r0 in range(0, 73, 14):
        cells = []
        for i in range(r0, min(73, r0 + 14)):
            cls = 'cell slip' if i in slip_idx else 'cell'
            extra = f'<span class="fix">{INT[i]}</span>' if i in slip_idx else ''
            cells.append(f'<div class="{cls}" title="position {i+1}"><span class="k">{KEY[i % 14]}</span>'
                         f'<span class="c">{CT[i]}</span><span class="p">{PT[i]}</span>{extra}</div>')
        rows.append('<div class="grow">' + ''.join(cells) + '</div>')
    return '\n'.join(rows)

# ---------- word-split interlinear ----------
def interlinear():
    out = []; i = 0
    for w in sol['intended_words']:
        L = len(w); c = CT[i:i + L]; p = PT[i:i + L]; k = ''.join(KEY[j % 14] for j in range(i, i + L))
        flag = any(j in slip_idx for j in range(i, i + L))
        out.append(f'<div class="g{" flag" if flag else ""}"><div class="kk">{k}</div><div class="c">{c}</div>'
                   f'<div class="p">{p}</div><div class="w">{w.lower()}</div></div>')
        i += L
    return ''.join(out)

# ---------- slips table ----------
def slips_table():
    r = []
    for s in sol['slips']:
        r.append(f'<tr><td class="n">{s["index"]+1}</td><td class="L">{s["key"]}</td><td class="L">{s["intended_plain"]}</td>'
                 f'<td class="L">{s["correct_cipher"]}</td><td class="L bad">{s["printed"]}</td><td class="L">{s["decrypts_to"]}</td></tr>')
    return ''.join(r)

# ---------- calibration table ----------
def cal_table():
    b = cal['null_vs_actual']['beau']; v = cal['null_vs_actual']['vig']; r = []
    for p in range(1, 25):
        bb = b[str(p)]; vv = v[str(p)]
        hl = ' class="hl"' if p == 14 else ''
        r.append(f'<tr{hl}><td class="n">{p}</td><td class="n">{bb["actual"]:.1f}</td><td class="n">{bb["null_mean"]:.1f} ± {bb["null_sd"]:.1f}</td>'
                 f'<td class="n">{bb["z"]:+.1f}</td><td class="mono small">{esc(bb["key"])}</td>'
                 f'<td class="n">{vv["actual"]:.1f}</td><td class="n">{vv["z"]:+.1f}</td></tr>')
    return ''.join(r)

# ---------- examples table ----------
def examples_rows():
    r = []
    for e in ex:
        mm = ', '.join(f'#{m["i"]+1}: {m["plain"]}+{m["key"]} printed <b>{m["printed"]}</b> (Beaufort {m["expected"]})' for m in e['mismatches'])
        r.append(f'<tr><td>{esc(e["name"])}</td><td class="n">{e["agree"]}/{e["total"]}</td><td class="mono small">{esc(e["beaufort_decrypt"])}</td><td class="small">{mm}</td></tr>')
    return ''.join(r)

# ---------- full key table: 14 column alphabets ----------
def key_alphabets():
    head = '<tr><th>pos</th><th>key</th>' + ''.join(f'<th>{c}</th>' for c in A) + '</tr>'
    rows = []
    for j, k in enumerate(KEY):
        rows.append(f'<tr><td class="n">{j+1}</td><td class="L">{k}</td>' + ''.join(
            f'<td class="L sm">{A[(A.index(k) - A.index(c)) % 26].lower()}</td>' for c in A) + '</tr>')
    return head + ''.join(rows)

def tableau():
    head = '<tr><th class="corner">C \\ P</th>' + ''.join(f'<th data-c="{x}">{A[x].lower()}</th>' for x in range(26)) + '</tr>'
    rows = []
    for r_ in range(26):
        rows.append(f'<tr><th data-r="{r_}">{A[r_]}</th>' + ''.join(
            f'<td data-r="{r_}" data-c="{c}">{A[(r_ + c) % 26].lower()}</td>' for c in range(26)) + '</tr>')
    return head + ''.join(rows)

top_crib = crib['GEHEIMSCHRIFT'][:5]
crib_rows = ''.join(f'<tr{" class=hl" if c["offset"]==41 else ""}><td class="n">{c["offset"]+1}</td><td class="mono">{c["fragment"]}</td><td class="n">{c["z"]:+.1f}</td></tr>' for c in top_crib)
pl = cal['planted']
freq = ' '.join(f'{k}&nbsp;{v}' for k, v in st['freq'].items() if v)

page = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
subs = {
    '%%GRID%%': grid(), '%%INTERLINEAR%%': interlinear(), '%%SLIPS%%': slips_table(), '%%CAL%%': cal_table(),
    '%%EXAMPLES%%': examples_rows(), '%%KEYALPHA%%': key_alphabets(), '%%TABLEAU%%': tableau(), '%%CRIB%%': crib_rows,
    '%%PL_EXACT%%': str(pl['exact']), '%%PL_N%%': str(pl['n']), '%%CT%%': CT, '%%PT%%': PT, '%%INT%%': INT,
    '%%CORR%%': sol['corrected_ciphertext'], '%%FREQ%%': freq, '%%IC%%': f'{st["ic"]:.3f}',
    '%%B14%%': f'{cal["null_vs_actual"]["beau"]["14"]["actual"]:.1f}', '%%B14M%%': f'{cal["null_vs_actual"]["beau"]["14"]["null_mean"]:.1f}',
    '%%B14S%%': f'{cal["null_vs_actual"]["beau"]["14"]["null_sd"]:.1f}', '%%B14Z%%': f'{cal["null_vs_actual"]["beau"]["14"]["z"]:.1f}',
    '%%B14MAX%%': f'{cal["null_vs_actual"]["beau"]["14"]["null_max"]:.1f}',
}
for k, v in subs.items(): page = page.replace(k, v)
assert '%%' not in page, page[page.find('%%') - 50: page.find('%%') + 50]
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)
print('wrote index.html', len(page))
