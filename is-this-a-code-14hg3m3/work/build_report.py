# Build index.html for the r/codes 14hg3m3 "Is this a code?" report from results/*.json
import json, os, collections, html
from PIL import Image
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..')
R = lambda f: json.load(open(os.path.join(ROOT, 'results', f), encoding='utf-8'))
G = R('glyphs.json')['glyphs']; ATOMS = R('glyphs.json')['atoms']
SPR = R('sprite_index.json'); VS = R('variant_scores.json'); OS_ = R('order_scores.json'); CAL = R('plant_calibration.json')
COV = R('coverage.json'); KO = R('korean_reference.json'); CMP = R('compose.json'); CL = R('clustering.json')

# display crop of the page (text area) at half scale
X0, Y0, X1, Y1 = 380, 330, 2860, 3990
im = Image.open(os.path.join(ROOT, 'src', '2tgnrdiafv7b1.jpg')).convert('RGB')
im.crop((X0, Y0, X1, Y1)).resize(((X1 - X0) // 2, (Y1 - Y0) // 2), Image.LANCZOS).save(os.path.join(ROOT, 'img', 'page_text.jpg'), quality=84)
VW, VH = (X1 - X0) // 2, (Y1 - Y0) // 2

INFO = {  # letter: (name, romanisation, 2-set keyboard key)
 'ㄱ': ('giyeok', 'g/k', 'r'), 'ㄲ': ('ssang-giyeok', 'kk', 'R'), 'ㄴ': ('nieun', 'n', 's'), 'ㄷ': ('digeut', 'd/t', 'e'), 'ㄸ': ('ssang-digeut', 'tt', 'E'),
 'ㄹ': ('rieul', 'r/l', 'f'), 'ㅁ': ('mieum', 'm', 'a'), 'ㅂ': ('bieup', 'b/p', 'q'), 'ㅃ': ('ssang-bieup', 'pp', 'Q'), 'ㅅ': ('siot', 's', 't'),
 'ㅆ': ('ssang-siot', 'ss', 'T'), 'ㅇ': ('ieung', 'silent / ng', 'd'), 'ㅈ': ('jieut', 'j', 'w'), 'ㅉ': ('ssang-jieut', 'jj', 'W'), 'ㅊ': ('chieut', 'ch', 'c'),
 'ㅋ': ('kieuk', 'k', 'z'), 'ㅌ': ('tieut', 't', 'x'), 'ㅍ': ('pieup', 'p', 'v'), 'ㅎ': ('hieut', 'h', 'g'),
 'ㅏ': ('a', 'a', 'k'), 'ㅐ': ('ae', 'ae', 'o'), 'ㅑ': ('ya', 'ya', 'i'), 'ㅒ': ('yae', 'yae', 'O'), 'ㅓ': ('eo', 'eo', 'j'), 'ㅔ': ('e', 'e', 'p'),
 'ㅕ': ('yeo', 'yeo', 'u'), 'ㅖ': ('ye', 'ye', 'P'), 'ㅗ': ('o', 'o', 'h'), 'ㅘ': ('wa', 'wa', 'hk'), 'ㅙ': ('wae', 'wae', 'ho'), 'ㅚ': ('oe', 'oe', 'hl'),
 'ㅛ': ('yo', 'yo', 'y'), 'ㅜ': ('u', 'u', 'n'), 'ㅝ': ('wo', 'wo', 'nj'), 'ㅞ': ('we', 'we', 'np'), 'ㅟ': ('wi', 'wi', 'nl'), 'ㅠ': ('yu', 'yu', 'b'),
 'ㅡ': ('eu', 'eu', 'm'), 'ㅢ': ('ui', 'ui', 'ml'), 'ㅣ': ('i', 'i', 'l')}
CONS = set('ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ')
cnt = collections.Counter(g['j'] for g in G); N = len(G)
first_line = {}
for g in G: first_line.setdefault(g['j'], g['line'])
NOTES = {'ㄲ': 'always drawn as two ㄱ side by side (41 times); ㄱ alone only 4 times', 'ㅃ': 'two ㅂ side by side', 'ㅆ': 'two ㅅ side by side',
         'ㅔ': 'drawn as ㅓ followed by a separate ㅣ', 'ㅒ': 'includes 10 “#” forms whose bars cross both strokes', 'ㅓ': 'includes 9 forms whose bar crosses the stroke (†)',
         'ㅑ': 'includes 6 forms whose two bars cross the stroke (‡)', 'ㅊ': 'drawn like 大 with a tick on top; the first one (line 1) is inked as a solid star',
         'ㅅ': 'line 26: a scribbled-out letter with ㅅ written above it counts as ㅅ', 'ㅈ': 'once only (line 15)', 'ㅛ': 'not before line 16', 'ㅠ': 'not before line 16'}
ORDER = 'ㄱㄲㅁㅂㅃㅅㅆㅇㅈㅊㅌㅎㅏㅐㅑㅒㅓㅔㅕㅗㅛㅜㅠㅣ'

def esc(s): return html.escape(str(s))
def sprite(c, size=40):
    if c not in SPR: return ''
    n = SPR[c]['n']; s = size / 72
    return f'<span class="gl" style="width:{size}px;height:{size}px;background-size:{int(27*72*s)}px {size}px;background-position:-{int(n*72*s)}px 0"></span>'

# ---------- tables ----------
key_rows = []
for c in ORDER:
    nm, rr, kb = INFO[c]
    key_rows.append(f'<tr data-j="{c}"><td>{sprite(c)}</td><td class="J">{c}</td><td>{nm}</td><td class="mono">{rr}</td><td class="mono">{kb}</td>'
                    f'<td class="num">{cnt[c]}</td><td class="num">{100*cnt[c]/N:.1f}%</td><td class="num">{first_line[c]}</td><td class="small">{esc(NOTES.get(c, ""))}</td></tr>')
ko_pct = {j: a for j, a, b in KO['rows']}
FULL = 'ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ'
full_cells = []
for c in FULL:
    k = cnt.get(c, 0); kp = ko_pct.get(c, 0.0)
    cls = 'absent' if k == 0 else ''
    full_cells.append(f'<div class="fc {cls}" title="{INFO[c][0]}"><b>{c}</b><span>{k if k else "–"}</span><i>{kp:.1f}%</i></div>')

def nullstr(v): return ', '.join(f'{x:.3f}' for x in v)
VNAMES = {'A_kk_bb_ss_e': 'main reading: ㄲ ㅃ ㅆ ㅔ as one letter (22 types, 725)', 'B_kk_bb_ss_e_ii': 'as main, and ㅣㅣ as one letter (23 types)',
          'C_kk_e': 'only ㄲ and ㅔ joined (20 types)', 'D_kk': 'only ㄲ joined (19 types)', 'E_atomic': 'every stroke-group separate (19 types, 834)', 'F_kk_bb_ss': 'doubled consonants joined, ㅓ+ㅣ separate (21 types)'}
var_rows = ''.join(f'<tr><td>{esc(VNAMES[k])}</td><td class="num">{v["real"]:.3f}</td><td class="num">{nullstr(v["nulls"])}</td><td class="num">{v["real"]-sum(v["nulls"])/len(v["nulls"]):+.3f}</td></tr>' for k, v in VS.items())
ord_rows = ''.join(f'<tr><td>{k}</td><td class="num">{v["real"]:.3f}</td><td class="num">{nullstr(v["nulls"])}</td><td class="num">{v["real"]-sum(v["nulls"])/len(v["nulls"]):+.3f}</td></tr>' for k, v in OS_.items())
cal = collections.defaultdict(list)
for r in CAL: cal[r['noise']].append(r)
cal_rows = ''.join(
    f'<tr><td class="num">{int(nz*100)}%</td><td class="num">{sum(r["score"] for r in rs)/len(rs):.3f}</td><td class="num">{sum(r["shuffled_null"] for r in rs)/len(rs):.3f}</td>'
    f'<td class="num">{sum(r["score"]-r["shuffled_null"] for r in rs)/len(rs):+.3f}</td><td class="num">{100*sum(r["accuracy"] for r in rs)/len(rs):.0f}%</td><td class="num">{100*sum(r["coverage"] for r in rs)/len(rs):.0f}%</td></tr>'
    for nz, rs in sorted(cal.items()))
realA = VS['A_kk_bb_ss_e']; realcov = COV['A_kk_bb_ss_e']['coverage']
nullcov = [COV[f'A_kk_bb_ss_e_null{k}']['coverage'] for k in range(4)]
cal_rows += (f'<tr class="hl"><td>this page</td><td class="num">{realA["real"]:.3f}</td><td class="num">{sum(realA["nulls"])/4:.3f}</td>'
             f'<td class="num">{realA["real"]-sum(realA["nulls"])/4:+.3f}</td><td class="num">?</td><td class="num">{100*realcov:.0f}% (nulls {", ".join(f"{100*x:.0f}%" for x in nullcov)})</td></tr>')
ko_rows = ''.join(f'<tr><td class="J">{j}</td><td>{INFO.get(j, ("",))[0]}</td><td class="num">{a:.1f}%</td><td class="num">{b:.1f}%</td></tr>' for j, a, b in KO['rows'][:14])
cl_rows = ''.join(f'<tr><td>{esc(k)}</td><td class="num">{v["real"]}</td><td class="num">{v["null_mean"]} ± {v["null_sd"]}</td><td class="num">{v["z"]}</td></tr>' for k, v in CL.items() if isinstance(v, dict) and 'z' in v)

# ---------- transcription block ----------
tr_rows = []
for k in range(1, 28):
    gs = [g for g in G if g['line'] == k]
    spans = ''.join(f'<span class="t{" u" if g["unsure"] else ""}" data-i="{g["i"]}">{g["j"]}</span>' for g in gs)
    at = ' '.join(a['glyph'] + ('?' if a['unsure'] else '') for a in ATOMS if a['line'] == k)
    tr_rows.append(f'<div class="trl"><span class="ln">{k}</span><span class="tg">{spans}</span><span class="ta">{esc(at)}</span></div>')

glyph_js = [dict(i=g['i'], l=g['line'], j=g['j'], a=g['atoms'], f=g['form'], u=g['unsure'],
                 x=round((g['x0'] - X0) / 2, 1), y=round((g['y0'] - Y0) / 2, 1), w=round((g['x1'] - g['x0']) / 2, 1), h=round((g['y1'] - g['y0']) / 2, 1)) for g in G]
info_js = {c: list(v) for c, v in INFO.items()}
count_js = dict(cnt)

page = open(os.path.join(HERE, 'report_template.html'), encoding='utf-8').read()
rep = {
    '%%VW%%': str(VW), '%%VH%%': str(VH), '%%GLYPHS%%': json.dumps(glyph_js, ensure_ascii=False), '%%INFO%%': json.dumps(info_js, ensure_ascii=False),
    '%%COUNTS%%': json.dumps(count_js, ensure_ascii=False), '%%KEYROWS%%': '\n'.join(key_rows), '%%FULLCELLS%%': ''.join(full_cells),
    '%%VARROWS%%': var_rows, '%%ORDROWS%%': ord_rows, '%%CALROWS%%': cal_rows, '%%KOROWS%%': ko_rows, '%%CLROWS%%': cl_rows,
    '%%TRROWS%%': '\n'.join(tr_rows), '%%N%%': str(N), '%%NATOMS%%': str(len(ATOMS)),
    '%%CMP_USED%%': str(CMP['used']), '%%CMP_LEFT%%': str(CMP['leftover']), '%%CMP_SYL%%': str(CMP['syllables']),
    '%%CMP_PCT%%': f"{100*CMP['used']/CMP['n']:.0f}", '%%CMP_SHUF%%': f"{100*CMP['shuffled_used_share']:.0f}", '%%CMP_SHUFMIN%%': f"{100*CMP['shuffled_min']:.0f}", '%%CMP_JOINED%%': f"{100*CMP['joined_lines']['used']/CMP['n']:.0f}",
    '%%KOSAME%%': f"{100*KO['korean_same_class']:.0f}", '%%NOTESAME%%': f"{100*KO['note_same_class']:.0f}", '%%KON%%': f"{KO['korean_n']:,}",
    '%%SPRW%%': str(27 * 72),
}
for k, v in rep.items(): page = page.replace(k, v)
assert '%%' not in page, [l for l in page.split('\n') if '%%' in l][:3]
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(page)
print('index.html written', len(page))
