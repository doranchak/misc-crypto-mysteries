"""Build index.html from work/results.json, work/history_compact.json and work/core.js.

Run from the report folder:  /opt/homebrew/bin/python3.11 -I work/build_report.py
"""
import html
import json

R = json.load(open('work/results.json'))
HC = json.load(open('work/history_compact.json'))
CORE = open('work/core.js').read()
PAGE_JS = open('work/page.js').read()

V = R['verification']
NAMES = {'pl5': ('排列5', 'Pái Liè 5 (“Arrangement 5”, Pick 5)', 'China Sports Lottery 体彩'),
         'ssq': ('双色球', 'Shuāng Sè Qiú (Double Color Ball)', 'China Welfare Lottery 福彩'),
         'dlt': ('大乐透', 'Dà Lè Tòu (Super Lotto)', 'China Sports Lottery 体彩')}
GAME_LABEL = {'pl5': '排列5 digits', 'ssq_red': '双色球 red', 'ssq_blue': '双色球 blue',
              'dlt_front': '大乐透 front', 'dlt_back': '大乐透 back'}
RULE_TEXT = {
    'repeat': 'repeat the previous draw (重号)',
    'hot': 'the most frequent in the last 50 draws (热号)',
    'cold': 'the longest-absent, “overdue” (冷号 / 遗漏)',
    'neighbour': 'one above or below the previous draw (邻号)',
    'trend': 'continue the step from the last two draws (趋势)',
    'sum_tail': 'last digit of the previous draw’s sum (和尾)',
    'random': 'random pick (control)',
}


def e(s):
    return html.escape(str(s))


def p2(n):
    return f'{n:02d}'


def fmt_p(p):
    return f'{p:.2g}' if p < 0.001 else f'{p:.3f}'


# ------------------------------------------------------------------ static tables
def ident_table():
    rows = []
    for i, tag in enumerate(('pl5', 'ssq', 'dlt'), 1):
        v = V[tag]
        cn, en, op = NAMES[tag]
        what = {'pl5': 'all five digits, one zone of 0–9 per position',
                'ssq': 'the 6 red balls (01–33); the blue ball is not shown',
                'dlt': 'the 5 front-zone balls (01–35); the 2 back-zone balls are not shown'}[tag]
        rule = {'pl5': '5 digits 0–9, daily', 'ssq': '6 of 33 red + 1 of 16 blue, Tue/Thu/Sun',
                'dlt': '5 of 35 front + 2 of 12 back, Mon/Wed/Sat'}[tag]
        rows.append(f'<tr><td>{i}</td><td><b>{cn}</b><br><span class="small muted">{e(en)}<br>{e(op)}</span></td>'
                    f'<td class="small">{e(rule)}</td><td class="small">{e(what)}</td>'
                    f'<td class="mono small">{v["first"]["period"]} – {v["last"]["period"]}<br>{v["first"]["date"]} – {v["last"]["date"]}</td>'
                    f'<td class="num"><b>{v["matches"]}/50</b></td></tr>')
    return ('<table class="t"><tr><th>Picture</th><th>Lottery</th><th>Game</th><th>What the chart shows</th>'
            '<th>Draws (period, dates)</th><th>Rows matching the official result</th></tr>' + ''.join(rows) + '</table>')


def transcription_tables():
    out = []
    t = R['table']
    # 排列5
    rows = []
    for r in t['pl5']:
        digs = ''.join(f'<b class="rep">{d}</b>' if red else str(d) for d, red in zip(r['chart'], r['red']))
        ok = '✓' if r['chart'] == r['official'] else '✗'
        rows.append(f'<tr><td class="num">{r["row"]}</td><td class="mono">{r["period"]}</td><td class="mono">{r["date"]}</td>'
                    f'<td class="mono dig">{digs}</td><td class="num">{r["sum"]}</td><td class="mono">{"".join(map(str, r["official"]))}</td><td class="ok">{ok}</td></tr>')
    out.append('<details><summary><b>Picture 1, 排列5</b>: 50 draws, 2021214–2021263</summary><div class="scroll">'
               '<table class="t compact"><tr><th>Chart row</th><th>Period</th><th>Date</th><th>Digits in the chart (bold = red in the app)</th>'
               '<th>Chart sum 和</th><th>Official</th><th></th></tr>' + ''.join(rows) + '</table></div></details>')
    for tag, title in (('ssq', 'Picture 2, 双色球 red balls'), ('dlt', 'Picture 3, 大乐透 front zone')):
        rows = []
        for r in t[tag]:
            ok = '✓' if r['chart'] == sorted(r['official']) else '✗'
            rows.append(f'<tr><td class="num">{r["row"]}</td><td class="mono">{r["period"]}</td><td class="mono">{r["date"]}</td>'
                        f'<td class="mono">{" ".join(map(p2, r["chart"]))}</td><td class="mono">{" ".join(map(p2, r["official"]))} '
                        f'<span class="muted">+ {" ".join(map(p2, r["extra"]))}</span></td><td class="ok">{ok}</td></tr>')
        v = V[tag]
        out.append(f'<details><summary><b>{title}</b>: 50 draws, {v["first"]["period"]}–{v["last"]["period"]}</summary><div class="scroll">'
                   '<table class="t compact"><tr><th>Chart row</th><th>Period</th><th>Date</th><th>Numbers in the chart</th>'
                   f'<th>Official ({"+ blue" if tag == "ssq" else "+ back zone"}, not in the picture)</th><th></th></tr>' + ''.join(rows) + '</table></div></details>')
    return '\n'.join(out)


def window_table():
    w = R['windows']
    a, s, d = w['pl5'], w['ssq'], w['dlt']
    rows = [
        ('Frequencies flat? (χ² test, p)', f'p = {a["p_all"]:.2f} (all 250 digits)<br><span class="small muted">per position: '
         + ', '.join(f'{x["p"]:.2f}' for x in a['positions']) + '</span>', f'p = {s["p"]:.2f}', f'p = {d["p"]:.2f}'),
        ('Number repeated from the previous draw (重号)', f'{a["same_digit_repeats"]} same digit in same position; expected {a["same_digit_repeats_expected"]:.1f}',
         f'{s["repeat_from_previous"]}; expected {s["repeat_expected"]:.1f}', f'{d["repeat_from_previous"]}; expected {d["repeat_expected"]:.1f}'),
        ('Neighbour of a previous number (邻号)', f'mean step between draws {a["mean_jump"]:.2f}; expected 3.30',
         f'{s["neighbours_of_previous"]}; expected {s["neighbours_expected"]:.1f}', f'{d["neighbours_of_previous"]}; expected {d["neighbours_expected"]:.1f}'),
        ('Average sum', f'{a["sum_mean"]:.1f} (sd {a["sum_sd"]:.1f}); expected 22.5 (sd 6.4)',
         f'{s["sum_mean"]:.1f}; expected {s["sum_mean_theory"]:.0f}', f'{d["sum_mean"]:.1f}; expected {d["sum_mean_theory"]:.0f}'),
        ('Odd share', '–', f'{s["odd_share"]:.3f}; expected {s["odd_share_theory"]:.3f}', f'{d["odd_share"]:.3f}; expected {d["odd_share_theory"]:.3f}'),
        ('Draws with a doubled digit (red in the app)', f'{a["draws_with_repeated_digit"]}; expected {a["draws_with_repeated_digit_expected"]:.1f}', '–', '–'),
        ('Sums: runs above/below 22.5, lag-1 correlation', f'{a["runs"]} runs, expected {a["runs_expected"]:.1f} (z = {a["runs_z"]:.2f}); r = {a["sum_lag1"]:.2f}', '–', '–'),
    ]
    return ('<table class="t"><tr><th>Test on the 50 draws shown</th><th>Picture 1, 排列5</th><th>Picture 2, 双色球 red</th><th>Picture 3, 大乐透 front</th></tr>'
            + ''.join(f'<tr><td>{a_}</td><td class="small">{b}</td><td class="small">{c}</td><td class="small">{d_}</td></tr>' for a_, b, c, d_ in rows)
            + '</table>')


def next_table():
    rows = []
    for tag in ('pl5', 'ssq', 'dlt'):
        n = R['next'][tag]
        dr = n['draw']
        if tag == 'pl5':
            actual = ''.join(map(str, dr['digits']))
            K = 5
        else:
            actual = ' '.join(map(p2, dr['main'])) + f' <span class="muted">+ {" ".join(map(p2, dr["extra"]))}</span>'
            K = len(dr['main'])
        first = True
        for rule, v in n['predictions'].items():
            if tag == 'pl5':
                pred = ''.join(f'<b class="hit">{x}</b>' if x == y else str(x) for x, y in zip(v['pred'], dr['digits']))
            else:
                pred = ' '.join(f'<b class="hit">{p2(x)}</b>' if x in dr['main'] else p2(x) for x in v['pred'])
            lead = (f'<td rowspan="{len(n["predictions"])}"><b>{NAMES[tag][0]}</b><br><span class="mono small">{dr["period"]}, {dr["date"]}</span>'
                    f'<br><span class="mono">{actual}</span></td>') if first else ''
            first = False
            rows.append(f'<tr>{lead}<td class="small">{e(RULE_TEXT[rule])}</td><td class="mono">{pred}</td><td class="num">{v["hits"]} of {K}</td></tr>')
    return ('<table class="t"><tr><th>Next draw (not in the pictures)</th><th>Rule applied to the 50 draws in the picture</th>'
            '<th>Prediction (<b class="hit">bold</b> = right)</th><th>Right</th></tr>' + ''.join(rows) + '</table>')


def backtest_table():
    rows = []
    for g in ('pl5', 'ssq_red', 'ssq_blue', 'dlt_front', 'dlt_back'):
        a, b = R['backtest'][g], R['backtest_2014'][g]
        for rule in a['rules']:
            ra, rb = a['rules'][rule], b['rules'][rule]
            if g == 'pl5':
                va, vb, ch = f'{ra["hit_rate"]*100:.2f}%', f'{rb["hit_rate"]*100:.2f}%', '10%'
            else:
                va, vb, ch = f'{ra["mean_overlap"]:.3f}', f'{rb["mean_overlap"]:.3f}', f'{a["chance_mean"]:.3f}'

            def zc(z):
                cls = ' class="num flag"' if abs(z) >= 2 else ' class="num"'
                return f'<td{cls}>{z:+.2f}</td>'
            rows.append(f'<tr><td>{GAME_LABEL[g]}</td><td class="small">{e(RULE_TEXT[rule])}</td><td class="num">{ch}</td>'
                        f'<td class="num">{va}</td>{zc(ra["z"])}<td class="num">{vb}</td>{zc(rb["z"])}</tr>')
    a = R['backtest']
    head = ('<table class="t compact"><tr><th>Game</th><th>Rule (window: last 50 draws)</th><th>Chance</th>'
            f'<th>All draws<br><span class="small">hit rate / mean right</span></th><th>z</th><th>Since 2014</th><th>z</th></tr>')
    return head + ''.join(rows) + '</table>'


def years_table():
    rows = ''.join(f'<tr><td class="mono">{y["year"]}</td><td class="num">{y["draws"]}</td><td class="num">{y["share_29_35"]*100:.1f}%</td>'
                   f'<td class="num">{y["mean"]:.2f}</td><td class="num">{y["chi2"]:.1f}</td><td class="num">{fmt_p(y["p"])}</td></tr>' for y in R['dlt_years'])
    return ('<table class="t compact"><tr><th>Year</th><th>Draws</th><th>Share of front balls 29–35 (chance 20%)</th>'
            '<th>Mean front ball (chance 18)</th><th>χ² (34 df)</th><th>p</th></tr>' + rows + '</table>')


# ------------------------------------------------------------------ page data for JS
page_data = {
    'verification': {k: {'first': v['first'], 'last': v['last'], 'start': v['start'],
                         'next': v['next']} for k, v in V.items()},
    'table': R['table'],
    'windows': {k: {kk: vv for kk, vv in v.items() if kk in ('counts', 'digit_counts')} for k, v in R['windows'].items()},
    'pl5_counts': R['pl5_checks']['counts'],
    'backtest': {era: {g: {'draws': b['draws'], 'chance': b.get('chance_mean', b.get('chance')),
                           'rules': {r: {'z': x['z'], 'v': x.get('mean_overlap', x.get('hit_rate'))} for r, x in b['rules'].items()}}
                       for g, b in R[era].items()} for era in ('backtest', 'backtest_2014')},
    'dlt_years': R['dlt_years'],
}

ver_ssq, ver_dlt, ver_p5 = V['ssq'], V['dlt'], V['pl5']
nx = R['next']
chk = R['pl5_checks']
bt = R['backtest']
bt14 = R['backtest_2014']
eras = R['dlt_eras']

HTML = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>邓昆 (@deng198510) “find the pattern in the picture”: three Chinese lottery trend charts</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--warn:#c2410c;--warn-soft:#fde7d9;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
--s1:#257de0;--s2:#f47230;--s3:#00b894;--grid:#e7e7e7;--axis:#c2c2c2;--ink2:#666666;--zoneA:#fdfde8;--zoneB:#fde9e2;--gridc:#c9dcef;--hdr:#e8f0fa;--rep:#c62828}}
@media (prefers-color-scheme: dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;--warn-soft:#3a2516;
--s1:#338ced;--s2:#e76624;--s3:#00a888;--grid:#303030;--axis:#474747;--ink2:#9c9c9c;--zoneA:#20231c;--zoneB:#2a1f1e;--gridc:#34404c;--hdr:#1f2a36;--rep:#ff7a70}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif}}
header,main{{max-width:1080px;margin:0 auto;padding:0 24px}} header{{padding-top:28px}} main{{padding-bottom:80px}}
h1{{font-size:26px;margin:0 0 4px}} h1 .sub{{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}}
h2{{font-size:20px;margin:0 0 6px}} h3{{font-size:16px;margin:18px 0 4px}} section{{margin-top:36px}} a{{color:var(--accent)}} p{{margin:6px 0 10px}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}}
.plain{{font:600 15px/1.7 var(--mono);background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:8px;padding:14px 20px;margin:12px 0;white-space:pre-wrap}}
.mono{{font-family:var(--mono)}} .muted{{color:var(--muted)}} .small{{font-size:13px}}
ul{{margin:6px 0 10px;padding-left:22px}} li{{margin:4px 0}}
blockquote{{margin:10px 0;padding:10px 16px;background:var(--panel);border:1px solid var(--line);border-left:4px solid var(--muted);border-radius:8px;font-size:16px}}
.callout{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 18px;margin:12px 0}}
.callout.key{{border-left:5px solid var(--good)}}
table.t{{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);width:100%;font-size:14px}}
table.t th,table.t td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}}
table.t th{{background:var(--soft);font-size:12px;color:var(--muted);font-weight:600}}
table.t.compact td{{padding:3px 8px}}
td.num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}} td.ok{{color:var(--good);font-weight:700}} td.flag{{font-weight:700;color:var(--warn)}}
b.rep{{color:var(--rep)}} b.hit{{color:var(--good);text-decoration:underline}} td.dig{{letter-spacing:3px}}
.scroll{{overflow-x:auto}}
details{{margin:8px 0}} details>summary{{cursor:pointer;padding:6px 0}}
.shots{{display:flex;gap:14px;flex-wrap:wrap;margin:10px 0}} .shots figure{{margin:0;flex:1 1 220px;max-width:330px}}
.shots img{{width:100%;border:1px solid var(--line);border-radius:8px;background:#fff}} .shots figcaption{{font-size:13px;color:var(--muted)}}
.controls{{display:flex;flex-wrap:wrap;gap:8px 18px;align-items:center;margin:8px 0;font-size:14px}}
.controls label{{display:inline-flex;gap:6px;align-items:center;cursor:pointer}}
.seg{{display:inline-flex;border:1px solid var(--line);border-radius:8px;overflow:hidden}} .seg button{{border:0;background:var(--panel);color:var(--ink);padding:6px 12px;font:inherit;cursor:pointer}}
.seg button.on{{background:var(--accent);color:#fff}}
button.go{{background:var(--accent);color:#fff;border:0;border-radius:6px;padding:6px 14px;font:inherit;cursor:pointer}}
select,input[type=number],textarea{{font:14px var(--mono);background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:5px 8px}}
textarea{{width:100%;min-height:90px}}
.viz{{display:flex;gap:16px;align-items:flex-start;flex-wrap:wrap}} .viz .rebuilt{{flex:1 1 560px;min-width:0}} .viz .orig{{flex:0 1 330px}}
.viz .orig img{{width:100%;border:1px solid var(--line);border-radius:8px}}
.tchart{{background:var(--panel);border:1px solid var(--line);border-radius:8px;overflow:auto;max-height:760px}}
.tchart svg{{display:block}}
.legend{{display:flex;gap:16px;flex-wrap:wrap;font-size:12px;color:var(--ink2);margin:4px 0}}
.legend span{{display:inline-flex;align-items:center;gap:6px}} .chart .legend svg,.legend svg{{width:auto;height:auto;flex:none;display:inline-block}}
.chart{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px 8px;margin:12px 0;position:relative}}
.chart h3{{margin:0 0 2px;font-size:15px}} .chart .cap{{font-size:13px;color:var(--ink2);margin:0 0 6px}}
.chart svg{{width:100%;height:auto;display:block}}
.multi{{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:12px}}
#tip{{position:fixed;pointer-events:none;background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:6px 9px;font-size:12.5px;line-height:1.45;box-shadow:0 4px 14px rgba(0,0,0,.15);display:none;z-index:10;max-width:320px}}
.out{{margin-top:10px}}
.kv{{display:grid;grid-template-columns:max-content 1fr;gap:2px 14px;font-size:14px}}
</style>
</head>
<body>
<div id="tip"></div>
<header>
<h1>邓昆 (@deng198510): “I bet no one can find the pattern in the picture!”
<span class="sub">Twitter post and direct message, 3 October 2021 · three phone screenshots of number grids</span></h1>
<div class="status">Explained, not a cipher: the pictures are three lottery trend charts showing 150 real draws (150/150 checked against official results)</div>
</header>
<main>

<section>
<h2>The message</h2>
<blockquote>I bet no one can find the pattern in the picture! The most powerful group can’t crack it!</blockquote>
<p class="small muted">From <a href="https://x.com/deng198510/status/1444747175154520073">@deng198510 on Twitter/X</a> (display name 邓昆, “Joined July 2021”), posted 2021-10-03 19:32 UTC (03:32 on 4 October, Beijing time), and sent the same day as a direct message. Text and images below come from an Evernote clip made that day.</p>
<div class="shots">
<figure><a href="img/chart1-pai-lie-5.png"><img src="img/chart1-pai-lie-5.png" alt="Screenshot 1: grid with period numbers 214–263, five blue digit columns, a sum column, and five zones of digits 0–9"></a><figcaption>Picture 1 (724 × 1168 px)</figcaption></figure>
<figure><a href="img/chart2-shuangseqiu-red.png"><img src="img/chart2-shuangseqiu-red.png" alt="Screenshot 2: grid of two-digit numbers 01–33, six per row, with a pink middle band"></a><figcaption>Picture 2 (724 × 1191 px)</figcaption></figure>
<figure><a href="img/chart3-daletou-front.png"><img src="img/chart3-daletou-front.png" alt="Screenshot 3: grid headed 01–35, five numbers per row, with pink bands"></a><figcaption>Picture 3 (720 × 1158 px)</figcaption></figure>
</div>
</section>

<section>
<h2>Answer</h2>
<div class="plain">Picture 1 = 排列5 (Pick 5) draws 2021214–2021263, 12 Aug – 30 Sep 2021
Picture 2 = 双色球 (Double Color Ball) red balls, draws 2021063–2021112, 8 Jun – 30 Sep 2021
Picture 3 = 大乐透 (Super Lotto) front zone, draws 2021064–2021113, 7 Jun – 29 Sep 2021</div>
<div class="callout key">
<p><b>Nothing is encoded in the pictures.</b> They are screenshots of the 走势图 (“trend chart”) screens of a Chinese lottery app. Every one of the 150 rows matches the official result for its draw. The dare asks for a way to <i>predict</i> the next draws from the past ones. Physically drawn balls carry no such pattern: the shown draws pass every randomness test below, and the usual chart-reading rules have scored at chance on every draw since 2014.</p>
<p>The charts end at the last draws before the National Day break (no draws 1–4 October 2021). The post came during that break. The next draws were:
<span class="mono">排列5 {"".join(map(str, nx["pl5"]["draw"]["digits"]))}</span> (5 Oct),
<span class="mono">双色球 {" ".join(map(p2, nx["ssq"]["draw"]["main"]))} + {p2(nx["ssq"]["draw"]["extra"][0])}</span> (5 Oct),
<span class="mono">大乐透 {" ".join(map(p2, nx["dlt"]["draw"]["main"]))} + {" ".join(map(p2, nx["dlt"]["draw"]["extra"]))}</span> (6 Oct).</p>
</div>
</section>

<section>
<h2>1. What the three pictures are</h2>
<p>A trend chart (走势图) gives every possible number its own column. Each row is one draw, and the drawn numbers are printed in their columns, so the eye can follow “hot”, “cold” and “slanting” numbers down the page. Because the column fixes the value, the charts can be read without OCR. A script finds the grid lines and records which cells hold ink (<a href="work/transcribe.py">work/transcribe.py</a>). Every 双色球 row yields exactly 6 numbers, and every 大乐透 row exactly 5.</p>
{ident_table()}
<p>Three details of the app’s screen in picture 1 confirm the reading:</p>
<ul>
<li>The sum column (和) equals the digit sum in <b>{chk["sum_column_matches"]}/50</b> rows.</li>
<li>The left panel prints some digits red and others blue. Red marks a digit that occurs twice or more in the same draw (e.g. 2 8 1 <b class="rep">9 9</b>). This rule fits all <b>{chk["red_rule_digits"]}/250</b> digits.</li>
<li>The bottom row 出号统计 (“number count”) gives how often each digit appeared in each position over the 50 draws. It matches the transcription in <b>{chk["count_row_matches"]}/50</b> cells. The note under it, 说明：点击最后空行上的空格，可以帮助记录选号, means “Tip: tap the cells of the last empty row to help you record your picks”: a betting aid.</li>
</ul>
<p>The partial header over picture 3 reads 前区号码走势, “front-zone number trend”. The four empty rows at the bottom of picture 1 are where the next draw would appear.</p>
</section>

<section>
<h2>2. Visualizer: the charts rebuilt from the transcription</h2>
<p>The three charts redrawn from the transcribed numbers, with the original screenshot alongside. Hover a row to see the full official draw, including the blue or back-zone balls the pictures leave out. The toggles mark the features chart readers look for. “Show the next draw” adds the draw the dare asked for.</p>
<div class="controls">
<span class="seg" id="vz-tabs"><button data-t="pl5" class="on">Picture 1 · 排列5</button><button data-t="ssq">Picture 2 · 双色球</button><button data-t="dlt">Picture 3 · 大乐透</button></span>
</div>
<div class="controls">
<label><input type="checkbox" id="vz-rep"> mark repeats from the previous draw (重号)</label>
<label><input type="checkbox" id="vz-nb"> mark neighbours ±1 (邻号)</label>
<label><input type="checkbox" id="vz-lines" checked> connect the digits (排列5)</label>
<label><input type="checkbox" id="vz-next"> show the next draw</label>
<label><input type="checkbox" id="vz-orig" checked> original screenshot</label>
</div>
<div class="legend" id="vz-legend"></div>
<div class="viz"><div class="rebuilt"><div class="tchart" id="vz-chart"></div></div><div class="orig" id="vz-orig-box"><img id="vz-img" src="img/chart1-pai-lie-5.png" alt="Original screenshot of the selected chart"></div></div>
</section>

<section>
<h2>3. Transcription and check against the official results</h2>
<p>Official results come from public draw histories: 500.com for 双色球 and 大乐透, and a GitHub mirror of 17500.cn for 排列5 (see Sources). The 50-row run of each chart was located by sliding it along the whole history. Only one offset matches all 50 rows. For a chance match of all 50 rows the odds are at most 10<sup>−250</sup> (排列5) and far smaller for the ball games.</p>
{transcription_tables()}
</section>

<section>
<h2>4. Is there any pattern in the 150 draws shown?</h2>
<p>If the pictures hid a pattern, the draws would differ from fair random draws in some measurable way. They don’t: every measure sits near its expected value.</p>
{window_table()}
<div class="multi">
<div class="chart"><h3>Picture 1 · 排列5: each digit, 250 digits</h3><p class="cap">Dashed line = expected 25</p><div id="fq-pl5"></div></div>
<div class="chart"><h3>Picture 2 · 双色球: each red ball, 300 balls</h3><p class="cap">Dashed line = expected 9.1</p><div id="fq-ssq"></div></div>
<div class="chart"><h3>Picture 3 · 大乐透: each front ball, 250 balls</h3><p class="cap">Dashed line = expected 7.1</p><div id="fq-dlt"></div></div>
</div>
<details><summary>Table view of the three frequency charts</summary><div id="fq-table" class="scroll"></div></details>
</section>

<section>
<h2>5. The draws the dare asked for</h2>
<p>A “pattern” would have to say something about the next row. These are the usual chart-reading rules applied to exactly the 50 draws in each picture, then scored against the draws of 5–6 October 2021:</p>
{next_table()}
<p class="small muted">The neighbour rule caught three 双色球 reds (04, 07, 22). That is luck: over 3,487 draws the same rule averages {bt["ssq_red"]["rules"]["neighbour"]["mean_overlap"]:.3f} reds right against {bt["ssq_red"]["chance_mean"]:.3f} for any 6 numbers. Three reds without the blue wins nothing.</p>
</section>

<section>
<h2>6. Backtest: the chart-reading rules over 22 years</h2>
<p>Each rule predicts every draw from the 50 draws before it, the same window the pictures show. It is then scored against the actual result: {bt["pl5"]["draws"]:,} 排列5 draws (2004–2026), {bt["ssq_red"]["draws"]:,} 双色球 draws (2003–2026) and {bt["dlt_front"]["draws"]:,} 大乐透 draws (2007–2026). z is the distance from chance in standard errors.</p>
<div class="chart"><h3>Distance from chance, rule by rule</h3><p class="cap">Grey band = within ±2 standard errors, where luck alone puts about 95% of results. Circles score all draws; diamonds score only draws since 2014.</p>
<div class="legend"><span><svg width="14" height="14"><circle cx="7" cy="7" r="5" fill="var(--s1)"/></svg>all draws</span><span><svg width="14" height="14"><path d="M7 1 L13 7 L7 13 L1 7Z" fill="var(--s2)"/></svg>since 2014</span></div>
<div id="zplot"></div></div>
<details><summary>Table view: hit rates and z for every rule</summary><div class="scroll">{backtest_table()}</div></details>
<p>From 2014 on, none of the 26 rule-and-game combinations is 2 standard errors from chance. The largest is |z| = {max(abs(x["z"]) for g in bt14.values() for x in g["rules"].values()):.2f}, and 26 tries at luck would be expected to produce about one result past 2. Over the whole history three results fall outside ±2: 大乐透 front “hot” (z = {bt["dlt_front"]["rules"]["hot"]["z"]:+.2f}), and 双色球 blue “hot” ({bt["ssq_blue"]["rules"]["hot"]["z"]:+.2f}) and “cold” ({bt["ssq_blue"]["rules"]["cold"]["z"]:+.2f}). About one is expected from 26 tries. The blue-ball frequencies are flat in both eras (χ² p = {R["ssq_blue_eras"][0]["p"]:.2f} before 2014, {R["ssq_blue_eras"][1]["p"]:.2f} after), so the two blue results read as noise. The 大乐透 result is too large for luck, and it traces to a real quirk in the early draws, described next. None of the three survives from 2014 on, and none has anything to do with the pictures.</p>
<h3>Side finding: 大乐透’s early draws favoured high numbers</h3>
<p>In 2007–2013 the front balls 29–35 came up about 27% of the time instead of 20% (χ² = {eras[0]["chi2"]:.0f} on 34 df, p ≈ {eras[0]["p"]:.0e}). From 2014 the frequencies are flat (χ² = {eras[1]["chi2"]:.0f}, p = {eras[1]["p"]:.2f}). This is consistent with a ball set or machine that was later replaced; the cause is not established here. The figures rest on one source (500.com history), not cross-checked against a second. In those years the five “hot” numbers averaged {R["dlt_front_2007_2013"]["rules"]["hot"]["mean_overlap"]:.2f} front balls right per draw instead of {R["dlt_front_2007_2013"]["chance_mean"]:.2f} (z = {R["dlt_front_2007_2013"]["rules"]["hot"]["z"]:.1f} over {R["dlt_front_2007_2013"]["draws"]} draws). That edge disappeared with the bias, and the 2021 charts come from the flat era.</p>
<div class="chart"><h3>大乐透: share of front-zone balls numbered 29–35, by year</h3><p class="cap">Dashed line = chance, 7 of 35 = 20%</p><div id="yrplot"></div></div>
<details><summary>Table view by year</summary><div class="scroll">{years_table()}</div></details>
</section>

<section>
<h2>7. Tools</h2>
<h3>Draw finder (decoder): which official draw is this?</h3>
<p>Paste one draw per line: 5 digits for 排列5 (<span class="mono">24406</span>), or ball numbers for 双色球/大乐透 (<span class="mono">05 06 21 25 28 33</span>). One line lists the closest official draws. Several lines search for the consecutive run they match, which is how the three pictures were dated.</p>
<div class="controls"><select id="df-game"><option value="auto">guess the lottery</option><option value="pl5">排列5</option><option value="ssq">双色球</option><option value="dlt">大乐透</option></select>
<button class="go" id="df-go">Find</button> <button class="go" id="df-demo">Load picture 3’s first 10 rows</button></div>
<textarea id="df-in">05 06 21 25 28 33</textarea>
<div class="out" id="df-out"></div>

<h3>Trend-chart maker (encoder): numbers → chart</h3>
<p>Type draws, one per line, and get a trend chart in the same layout. It starts with the ten official draws that followed each picture: the rows the pictures leave out.</p>
<div class="controls"><select id="en-game"><option value="pl5">排列5</option><option value="ssq">双色球</option><option value="dlt">大乐透</option></select><button class="go" id="en-go">Draw chart</button></div>
<textarea id="en-in"></textarea>
<div class="out tchart" id="en-out"></div>

<h3>Pattern tester</h3>
<p>Score a rule over the full official history. Each draw is predicted from the draws before it only.</p>
<div class="controls">
<select id="bt-game"><option value="pl5">排列5 digits</option><option value="ssq_red">双色球 red</option><option value="ssq_blue">双色球 blue</option><option value="dlt_front" selected>大乐透 front</option><option value="dlt_back">大乐透 back</option></select>
<select id="bt-rule"></select>
<label>window <input type="number" id="bt-w" value="50" min="5" max="500" step="5" style="width:72px"></label>
<select id="bt-since"><option value="0">all draws</option><option value="2014001">since 2014</option><option value="2018001">since 2018</option><option value="2021001">since 2021</option></select>
<button class="go" id="bt-go">Run</button></div>
<div class="out" id="bt-out"></div>
</section>

<section>
<h2>Sources and method</h2>
<ul>
<li>Post: <a href="https://x.com/deng198510/status/1444747175154520073">x.com/deng198510/status/1444747175154520073</a>, by @deng198510 (邓昆). The time comes from the post ID. The page itself could not be fetched for this report; the text and the three images come from the 2021 Evernote clip of the post and the direct message. Those copies are macOS screenshots of the images (no text chunks, no bytes after the image end). The files as originally posted were not available, so they could not be checked for hidden data.</li>
<li>双色球 and 大乐透 histories: 500.com draw tables, <a href="https://datachart.500.com/ssq/history/newinc/history.php?start=03001&amp;end=26999">ssq</a> and <a href="https://datachart.500.com/dlt/history/newinc/history.php?start=07001&amp;end=26999">dlt</a> (fetched 2026-12-07; saved as <a href="work/data/ssq_history.csv">ssq_history.csv</a>, <a href="work/data/dlt_history.csv">dlt_history.csv</a>).</li>
<li>排列5 history: <a href="https://github.com/BrookeMa/pl5-data">BrookeMa/pl5-data</a>, a daily mirror of data.17500.cn/pl5_asc.txt (saved as <a href="work/data/pl5_history.csv">pl5_history.csv</a>). The official sporttery.cn API and several Chinese results sites refused or geo-blocked requests. Picture 1’s own sum column and count row check the reading independently.</li>
<li>Code: <a href="work/transcribe.py">transcribe.py</a> (cell reading), <a href="work/analyze.py">analyze.py</a> (checks, statistics, backtests → <a href="work/results.json">results.json</a>), <a href="work/core.js">core.js</a> (the rules used by this page’s tools; it reproduces analyze.py’s backtests exactly), <a href="work/build_report.py">build_report.py</a>.</li>
</ul>
</section>
</main>
<script type="application/json" id="data">{json.dumps(page_data, separators=(",", ":"), default=float)}</script>
<script type="application/json" id="hist">{json.dumps(HC, separators=(",", ":"))}</script>
<script>
{CORE}
{PAGE_JS}
</script>
</body>
</html>
'''
open('index.html', 'w').write(HTML)
print('index.html', len(HTML))
