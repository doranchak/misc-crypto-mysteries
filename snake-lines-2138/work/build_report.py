# Build ../index.html from report_template.html and the files in ../results and ../src.
#   python3 -I build_report.py <folder snake-lines-2138>
import sys, os, json, hashlib, html
F = sys.argv[1]
R = lambda *p: os.path.join(F, *p)
tpl = open(R('work', 'report_template.html'), encoding='utf-8').read()
viz = json.load(open(R('results', 'viz_data.json'), encoding='utf-8'))
zvp = json.load(open(R('results', 'zip_vs_plain.json'), encoding='utf-8'))
summ = json.load(open(R('results', 'decode_summary.json'), encoding='utf-8'))
l2 = open(R('results', 'layer2_plaintext.txt'), encoding='utf-8').read().strip()
l1 = open(R('results', 'layer1_text.txt'), encoding='utf-8').read().rstrip('\x00\n')
esc = html.escape
sub = {}
sub['L2_TEXT'] = esc(l2)
sub['L1_TEXT'] = esc(l1)
ct = viz['l2']['ct']
sub['L2_CT_HEX'] = '\n'.join(' '.join(ct[i:i + 2] for i in range(j, min(j + 64, len(ct)), 2)) for j in range(0, len(ct), 64))
# files
rows = []
for rel, note in [('src/zip_download/snake_lines_2138.zip', 'Drive 1CIRRQg80…, as downloaded'),
                  ('src/zip_extracted/snake_lines_2138.png', '1536×1024 RGB PNG; carries layer 1'),
                  ('src/layer2_png/snake_lines_2138_layer2.png', 'Drive 1Jrzo31…; same image, carries layer 2 (+ C2PA chunk)'),
                  ('src/reddit/arcticshift_1ymze06.json', 'archived clue post')]:
    b = open(R(*rel.split('/')), 'rb').read()
    rows.append(f'<tr><td><a href="{rel}"><code>{rel}</code></a></td><td class="num">{len(b):,}</td>'
                f'<td><code style="font-size:.75em">{hashlib.sha256(b).hexdigest()}</code></td><td>{esc(note)}</td></tr>')
sub['FILES_TABLE'] = '\n'.join(rows)
# sensitivity
rows = []
for r in summ['layer2_sensitivity']:
    if r['order'] == 'boustro' and r['chans'] == 'BGR':
        b = ' style="font-weight:600"' if r['T'] == 202 else ''
        rows.append(f'<tr{b}><td class="num">{r["T"]}</td><td class="num">{r["header"]}</td><td class="num">{r["bad_utf8"]}</td><td class="num">{r["greek_ok"]}</td></tr>')
sub['SENS_TABLE'] = '\n'.join(rows)
# key
K = 'WHITE202OX'
sub['KEY_HEAD'] = ''.join(f'<td class="num">{i}</td>' for i in range(10))
sub['KEY_CHARS'] = ''.join(f'<td class="num"><code>{c}</code></td>' for c in K)
sub['KEY_HEX'] = ''.join(f'<td class="num"><code>{ord(c):02x}</code></td>' for c in K)
# isopsephy table
MORSE = ['—————', '·————', '··———', '···——', '····—', '·····', '—····', '——···', '———··', '————·']
VAL = list(zip('αβγδεϛζηθικλμνξοπϙρστυφχψωϡ', [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 600, 700, 800, 900]))
uses = {}
for kind, v, tok in zvp['tokens']:
    uses[v] = uses.get(v, 0) + 1
def hexform(v):
    h = format(v, 'X')
    return h if len(h) % 2 == 0 or v > 255 else '0' + h
rows = []
for c, v in VAL:
    rows.append(f'<tr><td class="greek">{c} {c.upper() if c not in "ϛϙϡ" else ""}</td><td class="num">{v}</td><td><code>{hexform(v)}</code></td>'
                f'<td><code>{":".join(MORSE[int(d)] for d in str(v))}</code></td><td class="num">{uses.get(v, 0)}</td></tr>')
sub['ISO_TABLE'] = '\n'.join(rows)
sub['MORSE_HEAD'] = ''.join(f'<td class="num">{d}</td>' for d in range(10))
sub['MORSE_ROW'] = ''.join(f'<td><code>{m}</code></td>' for m in MORSE)
sub['T_OPTS'] = ''.join(f'<option>{t}</option>' for t in range(196, 207))
# clause lines
lines = zvp['lines']
sub['LINES_TABLE'] = '\n'.join(f'<tr><td class="greek">{esc(l.strip())}</td><td>{"forward →" if k % 2 == 0 else "← reversed"}</td></tr>' for k, l in enumerate(lines))
sub['LINES_JSON'] = json.dumps([l.strip() for l in lines], ensure_ascii=False)
rows = []
for d in zvp['diffs']:
    exp = f'{d["expected"]} ({", ".join(map(str, d["exp_vals"]))})' if d['expected'] else '(nothing)'
    toks = '<br>'.join(f'<code>{esc(t)}</code>' for t in d['zip_tokens'])
    rows.append(f'<tr><td class="greek">{esc(exp)}</td><td class="greek">{esc(d["zip"])}</td><td>{toks}</td></tr>')
sub['DIFF_TABLE'] = '\n'.join(rows)
sub['VIZDATA'] = json.dumps(viz, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
out = tpl
for k, v in sub.items():
    assert '{{' + k + '}}' in out, k
    out = out.replace('{{' + k + '}}', v)
left = [x for x in __import__('re').findall(r'\{\{[A-Z0-9_]+\}\}', out)]
assert not left, left
open(R('index.html'), 'w', encoding='utf-8').write(out)
print('wrote index.html', len(out))
