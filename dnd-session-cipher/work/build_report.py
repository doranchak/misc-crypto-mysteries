"""Build index.html for the D&D-session note (r/Decoders 1b0v9an / r/codes 1b2wble).
usage (from the report folder): /opt/homebrew/bin/python3.11 -I work/build_report.py
Reads src/, results/, img/; writes index.html."""
import json, os, re, html, collections
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
J = lambda p: json.load(open(os.path.join(ROOT, p)))
esc = html.escape
CT = open(os.path.join(ROOT, 'src', 'ciphertext.txt')).read().strip()
dec = J('src/reddit/decoders_1b0v9an.json'); cod = J('src/reddit/codes_1b2wble.json')
dead = J('results/deadends.json'); kn = J('results/keyboard_nulls.json'); ks = J('results/keyboard_stats.json')
poly = J('results/polyphonic_summary.json')

words = re.findall('[a-z]+', CT.lower()); letters = ''.join(words); NL = len(letters)
NB = sum(len(w) - 1 for w in words)
FIRSTS = ''.join(w[0] for w in words).upper(); CAPS = ' '.join(c for c in CT if c.isupper())
cnt = collections.Counter(letters)
ROWS = ['qwertyuiop', 'asdfghjkl', 'zxcvbnm']
LEFT = set('qwertasdfgzxcvb')
FNAME = {0: 'left little', 1: 'left ring', 2: 'left middle', 3: 'left index', 4: 'left index', 5: 'right index', 6: 'right index', 7: 'right middle', 8: 'right ring', 9: 'right little'}
FSHORT = {0: 'Lp', 1: 'Lr', 2: 'Lm', 3: 'Li', 4: 'Li', 5: 'Ri', 6: 'Ri', 7: 'Rm', 8: 'Rr', 9: 'Rp'}
KEYPOS = {c: (r, i) for r, row in enumerate(ROWS) for i, c in enumerate(row)}
RNAME = ['top', 'home', 'bottom']

def fmt_dt(s):
    if not s: return ''
    return s[:16].replace('T', ' ') + ' UTC'

# ---------- thread rendering
def body_html(b):
    b = esc(b or '')
    b = re.sub(r'(https?://[^\s<]+)', r'<a href="\1">\1</a>', b)
    return b.replace('\n', '<br>')
def thread_html(d, sub, pid):
    pa = d['post_attrs']; out = []
    url = 'https://www.reddit.com' + pa['permalink']
    out.append(f'<div class="card"><div class="label">r/{sub} &middot; post <a href="{url}"><code>{pid}</code></a> &middot; {fmt_dt(pa["created-timestamp"])}</div>')
    out.append(f'<p><b>{esc(pa["post-title"])}</b> &mdash; by <a href="https://www.reddit.com/user/{pa["author"]}">u/{pa["author"]}</a>'
               f' ({esc(pa.get("post-type",""))}, score {pa.get("score")}, {pa.get("comment-count")} comments)</p>')
    if pa.get('post-type') == 'crosspost':
        out.append('<p class="small">Crosspost of the r/Decoders thread; the post body shown on the page is the original text.</p>')
    out.append(f'<pre class="ct">{esc(d["post_body"])}</pre>')
    out.append('<div class="thread">')
    for c in d['comments']:
        dep = int(c['depth'] or 0)
        out.append(f'<div class="cmt" style="margin-left:{dep*22}px"><div class="meta"><a href="https://www.reddit.com/user/{c["author"]}">u/{c["author"]}</a>'
                   f' &middot; {fmt_dt(c["created"])} &middot; score {c["score"]} &middot; <code>{c["thingid"]}</code></div><div>{body_html(c["body"])}</div></div>')
    out.append('</div></div>')
    return '\n'.join(out)

# ---------- statistics tables
freq_rows = ''.join(f'<tr><td class="mono">{c}</td><td class="num">{n}</td><td class="num">{100*n/NL:.1f}%</td>'
                    f'<td>{RNAME[KEYPOS[c][0]]} row</td><td>{"left" if c in LEFT else "right"}</td><td>{FNAME[KEYPOS[c][1]]}</td></tr>'
                    for c, n in cnt.most_common())
absent = [c for c in 'abcdefghijklmnopqrstuvwxyz' if c not in cnt]
absent_rows = ''.join(f'<tr><td class="mono">{c}</td><td>{RNAME[KEYPOS[c][0]]} row</td><td>{"left" if c in LEFT else "right"}</td><td>{FNAME[KEYPOS[c][1]]}</td></tr>' for c in absent)
fingers = collections.OrderedDict()
for f in [0, 1, 2, 3, 6, 7, 8, 9]:
    fingers[f] = [c for c in 'qwertyuiopasdfghjklzxcvbnm' if FSHORT[KEYPOS[c][1]] == FSHORT[f]]
finger_rows = ''
for f, ks_ in fingers.items():
    used = [f'<b>{c}</b>&nbsp;{cnt[c]}' for c in ks_ if cnt[c]]; unused = [c for c in ks_ if not cnt[c]]
    tot = sum(cnt[c] for c in ks_)
    finger_rows += f'<tr><td>{FNAME[f]}</td><td class="mono">{" ".join(ks_)}</td><td class="mono">{", ".join(used) or "&ndash;"}</td><td class="mono">{" ".join(unused) or "&ndash;"}</td><td class="num">{tot}</td><td class="num">{100*tot/NL:.0f}%</td></tr>'

# contact table
s_ = '_' + '_'.join(words) + '_'
order = [c for c, _ in cnt.most_common()]
cols = ['_'] + order
ctab = '<table class="contact"><tr><th></th>' + ''.join(f'<th>{c if c != "_" else "&#9251;"}</th>' for c in cols) + '</tr>'
for a in cols:
    ctab += f'<tr><th>{a if a != "_" else "&#9251;"}</th>'
    for b in cols:
        n = sum(1 for i in range(len(s_) - 1) if s_[i] == a and s_[i+1] == b)
        ctab += f'<td class="{"z" if not n else ("h" if n >= 5 else "")}">{n or ""}</td>'
    ctab += '</tr>'
ctab += '</table>'

# word families (near repeats)
fam = [('nvm', ['nvm', 'nvmx', 'nvmrkx', 'vvnvm', 'rmnvmr']),
       ('xrivj', ['xrivj', 'xrivjivj']),
       ('tvmwmh', ['tvmwmh', 'tvmwmhj']),
       ('xmrwmvm', ['xmrwmvmx', 'xmrwmvmxjr', 'xmrwmvmr']),
       ('krtjr', ['tkrtjrivn', 'jykrtjrivn', 'jykrtjr', 'jykttjr']),
       ('jr', ['jr', 'xmrwmvmxjr', 'jykrtjr'])]
def hands(w): return ''.join('L' if c in LEFT else 'R' for c in w)
fam_rows = ''.join(f'<tr><td class="mono">{esc(k)}</td><td class="mono">' + ', '.join(f'{w} <span class="small">({hands(w)}; &times;{words.count(w)})</span>' for w in ws) + '</td></tr>' for k, ws in fam)

wl = collections.Counter(len(w) for w in words)
wl_row = ''.join(f'<td class="num">{wl.get(L,0)}</td>' for L in range(1, 11))

# word table
wt = ''.join(f'<tr><td class="num">{i+1}</td><td class="mono">{w}</td><td class="num">{len(w)}</td><td class="mono">{hands(w)}</td></tr>' for i, w in enumerate(words))

# polyphonic table
def prow(name, label, cls=''):
    v = poly[name]
    acc = f'{100*v["accuracy_best"]:.0f}%' if 'accuracy_best' in v else '&ndash;'
    return f'<tr class="{cls}"><td>{label}</td><td class="num">{v["best_score"]:.0f}</td><td class="num">{100*v["coverage_best"]:.0f}%</td><td class="num">{100*v["restart_agreement"]:.0f}%</td><td class="num">{acc}</td></tr>'
prows = prow('real', 'the D&amp;D text', 'hl')
for k, lab in [('real_reversed', 'text reversed'), ('real_words_reversed', 'each word reversed'), ('real_word_order_reversed', 'word order reversed'), ('real_typo_fixed(jykttjr->jykrtjr)', 'with jykttjr &rarr; jykrtjr')]:
    prows += prow(k, lab)
eng = [k for k in poly if k.startswith('control_english')]; ger = [k for k in poly if k.startswith('control_german')]; nul = [k for k in poly if k.startswith('null_shuffled')]
for k in eng: prows += prow(k, f'control: English, 14-letter many-to-one key #{k.split("_")[-1]}')
for k in ger: prows += prow(k, f'control: German, 14-letter many-to-one key #{k.split("_")[-1]}')
for k in nul: prows += prow(k, f'null: D&amp;D letters shuffled #{k.split("_")[-1]}')
msh = [k for k in poly if k.startswith('control_mash')]
for k in msh: prows += prow(k, f'keyboard-mash model text #{k.split("_")[-1]} (section 9.3)')
def rng_(ks, f): v = [poly[k][f] for k in ks]; return min(v), max(v)
e_lo, e_hi = rng_(eng, 'best_score'); g_lo, g_hi = rng_(ger, 'best_score'); n_lo, n_hi = rng_(nul, 'best_score')
m_lo, m_hi = rng_(msh, 'best_score') if msh else (0, 0)
def where(x, lo, hi): return 'inside' if lo <= x <= hi else ('above' if x > hi else 'below')
real_s = poly['real']['best_score']
cmp_txt = (f"below every English control and {where(real_s, g_lo, g_hi)} the range of <b>German</b> prose under the same kind of key ({g_lo:.0f}&ndash;{g_hi:.0f}; the English model cannot read German, so this is the &lsquo;not English&rsquo; band), "
           f"and {where(real_s, m_lo, m_hi)} its own shuffled letters ({n_lo:.0f}&ndash;{n_hi:.0f}) and the keyboard-mash model texts of section&nbsp;9.3 ({m_lo:.0f}&ndash;{m_hi:.0f}). Neither of those has the note&rsquo;s repeated words and rigid letter contacts, which give any n-gram scorer something to fit")
ea_lo, ea_hi = rng_(eng, 'accuracy_best'); ec_lo, ec_hi = rng_(eng, 'coverage_best')
real = poly['real']

# keyboard null table
def knrow(k, label):
    o = kn['observed'][k]; a = kn['shuffled_cipher_letters'][k]; b = kn['english_polyphonic_onto_same_14_letters'][k]
    side = 'p_ge' if o > a['mean'] else 'p_le'
    pa = a[side]; pb = b[side] if o > b['mean'] else b['p_le' if side == 'p_ge' else 'p_ge']
    pfmt = lambda p: ('&lt;&nbsp;0.0002' if p == 0 else f'{p:.4f}')
    z = (o - a['mean']) / a['sd'] if a['sd'] else 0
    return (f'<tr><td>{label}</td><td class="num"><b>{100*o:.1f}%</b></td><td class="num">{100*a["mean"]:.1f}% &plusmn; {100*a["sd"]:.1f}</td><td class="num">{z:+.1f}</td><td class="num">{pfmt(pa)}</td>'
            f'<td class="num">{100*b["mean"]:.1f}% &plusmn; {100*b["sd"]:.1f}</td><td class="num">{pfmt(b[side])}</td></tr>')
knrows = (knrow('alternation', 'letter pairs that switch hands') + knrow('index_to_index_cross_hand', 'index finger &rarr; other index finger') +
          knrow('same_finger_distinct', 'two different keys, same finger') + knrow('adjacent_keys', 'neighbouring keys') + knrow('doubles', 'same letter twice (vv, tt, jj, xx)'))

ksr = ks['index_finger_share']
md = dead['monome_dinome_parses']
md_rows = ''.join(f'<tr><td class="mono">{" ".join(R)}</td><td class="num">{v["tokens"]}</td><td class="num">{v["distinct"]}</td><td class="num">{v["IC"]:.3f}</td><td class="num">{100*v["top6_share"]:.0f}%</td></tr>' for R, v in md.items())
bij = dead['bijective_maps_dictionary_coverage']
bij_best = sorted(bij.items(), key=lambda x: -x[1])[:5]
eb = dead['english_158_windows']

data_js = json.dumps({'ct': CT, 'counts': dict(cnt)})
TH_DEC = thread_html(dec, 'Decoders', '1b0v9an'); TH_COD = thread_html(cod, 'codes', '1b2wble')

HTML = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>D&amp;D session note "Nv tkrtjrivn re jykttjr": keyboard-typed fake language, not a cipher</title>
<style>
:root{{color-scheme:light;--bg:#f9f9f9;--fg:#191919;--muted:#666;--line:#dcdcd4;--card:#fff;--accent:#0b6e4f;--accent-bg:#e3f3ec;--warn:#a4400f;--warn-bg:#fbeadf;
--L:#2563eb;--Lbg:#dbe7fd;--R:#ea580c;--Rbg:#fde4d4;--mono:Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
main{{max-width:1000px;margin:0 auto;padding:32px 20px 80px}}
h1{{font-size:1.6rem;margin:0 0 4px;line-height:1.25}} h2{{font-size:1.2rem;margin:44px 0 8px;padding-top:10px;border-top:1px solid var(--line)}} h3{{font-size:1rem;margin:22px 0 6px}}
p{{margin:8px 0}} .sub{{color:var(--muted);margin-bottom:18px}} code,.mono{{font-family:var(--mono);font-size:.9em}} a{{color:var(--accent)}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}}
.answer{{background:var(--accent-bg);border-color:var(--accent)}} .answer .pt{{font-size:1.15rem;font-weight:600;line-height:1.45;margin-top:2px}}
.label{{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}}
pre.ct{{font-family:var(--mono);font-size:.95rem;white-space:pre-wrap;word-break:break-word;margin:6px 0}}
.note{{background:var(--warn-bg);border:1px solid var(--warn);border-radius:8px;padding:10px 14px;font-size:.95rem;margin:12px 0}}
table{{border-collapse:collapse;font-size:.9rem}} th,td{{border-bottom:1px solid var(--line);padding:4px 10px;text-align:left;vertical-align:top}} th{{color:var(--muted);font-weight:600}}
td.num,th.num{{text-align:right;font-variant-numeric:tabular-nums}} tr.hl td{{background:var(--accent-bg)}}
ul,ol{{margin:6px 0 6px 22px;padding:0}} li{{margin:4px 0}} .small{{font-size:.86rem;color:var(--muted)}}
details{{margin:8px 0}} summary{{cursor:pointer;color:var(--muted);font-size:.9rem}}
.toc ol{{columns:2;column-gap:30px}} @media (max-width:700px){{.toc ol{{columns:1}}}}
.tiles{{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:12px 0}} @media (max-width:760px){{.tiles{{grid-template-columns:repeat(2,1fr)}}}}
.tile{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:10px 14px}} .tile .v{{font-size:1.5rem;font-weight:650;line-height:1.2}} .tile .k{{font-size:.82rem;color:var(--muted)}}
.scroll{{overflow-x:auto}}
.thread .cmt{{border-left:3px solid var(--line);padding:4px 10px;margin:8px 0}} .thread .meta{{font-size:.82rem;color:var(--muted)}}
table.contact{{font-family:var(--mono);font-size:.8rem}} table.contact td,table.contact th{{padding:2px 6px;text-align:center;border:1px solid var(--line)}}
table.contact td.z{{color:#ccc}} table.contact td.h{{background:var(--accent-bg);font-weight:700}}
/* visualizer */
#vtext{{font-family:var(--mono);font-size:22px;line-height:1.3;user-select:none;margin:6px 0}}
#vtext .w{{display:inline-block;margin:0 .55em 20px 0;border-radius:6px;padding:0 2px}} #vtext.nof .w{{margin-bottom:6px}} #vtext .w.sel{{background:#f3f0c0}}
#vtext .c{{display:inline-block;position:relative;text-align:center;min-width:1.05em;cursor:pointer;border-radius:3px}}
#vtext .c.L{{color:var(--L)}} #vtext .c.R{{color:var(--R)}} #vtext .c.p{{color:#444}}
#vtext .c .f{{position:absolute;left:50%;transform:translateX(-50%);top:100%;font-size:10px;line-height:1.2;color:#888;white-space:nowrap}}
#vtext.nof .c .f{{display:none}} #vtext .c.hl{{background:#ffe680;outline:1px solid #c9a400}}
.kb{{display:inline-block;margin:6px 0}} .kb .row{{display:flex;margin:3px 0}} .kb .key{{width:46px;height:46px;margin:0 3px;border:1px solid #999;border-radius:7px;display:flex;flex-direction:column;align-items:center;justify-content:center;font-family:var(--mono);font-weight:700;background:#eee;color:#aaa;position:relative}}
.kb .key.L{{background:var(--Lbg);color:var(--L)}} .kb .key.R{{background:var(--Rbg);color:var(--R)}} .kb .key small{{font-weight:400;font-size:10px;color:#555}}
.kb .key.on{{outline:3px solid #c9a400;background:#ffe680}} .kb .key .ord{{position:absolute;top:1px;right:3px;font-size:10px;color:#000}}
#vinfo{{min-height:3.2em}}
textarea{{width:100%;font-family:var(--mono);font-size:.95rem;padding:8px;border:1px solid var(--line);border-radius:8px;background:#fff}}
input[type=text]{{font-family:var(--mono);font-size:.95rem;padding:5px 8px;border:1px solid var(--line);border-radius:6px;width:100%}}
button{{font:inherit;padding:5px 14px;border-radius:7px;border:1px solid var(--accent);background:var(--accent-bg);color:var(--accent);cursor:pointer;margin:4px 6px 4px 0}}
.outbox{{font-family:var(--mono);background:#fafaf7;border:1px solid var(--line);border-radius:8px;padding:8px 10px;white-space:pre-wrap;word-break:break-word;min-height:2.4em}}
.il{{display:inline-block;text-align:center;margin:0 1px 8px;vertical-align:top;font-family:var(--mono)}} .il .t{{font-weight:700}} .il .b{{font-size:.72rem;color:#666;line-height:1.1}}
</style></head><body><main>

<h1>&ldquo;I got thrown this in a D&amp;D session&rdquo;: a keyboard-typed fake language, not a cipher</h1>
<p class="sub">A 30-word, 158-letter message that a Dungeons &amp; Dragons player received from the DM, posted to r/Decoders by
<a href="https://www.reddit.com/user/JoelTheF0x">u/JoelTheF0x</a> on 26&nbsp;February&nbsp;2024 and cross-posted to r/codes by
<a href="https://www.reddit.com/user/YefimShifrin">u/YefimShifrin</a> as &ldquo;Interesting case from r/Decoders. DnD cipher.&rdquo; (flair &ldquo;Unsolved&rdquo;).
This report was written on 26&nbsp;December&nbsp;2026.</p>

<div class="card answer"><div class="label">Verdict (statistical; neither the DM nor OP has confirmed it)</div>
<div class="pt">No English message can be recovered. The text behaves like pseudo-words typed on a QWERTY keyboard with the two index fingers taking turns, the way people type a &ldquo;foreign language&rdquo; for a game.</div>
<ul>
<li><b>No letter substitution fits.</b> 14 distinct letters and an index of coincidence of 0.109 rule out every one-to-one cipher (Caesar, Atbash, keyword, Vigen&egrave;re).
A many-to-one (polyphonic / ACA &ldquo;Key Phrase&rdquo;) solver that recovers {100*ea_lo:.0f}&ndash;{100*ea_hi:.0f}% of English test texts of the same size and shape finds nothing here. Its best score sits among German test texts, well below English, and its two best restarts agree on only {100*poly['real']['restart_agreement']:.0f}% of the letters (English tests: {100*min(poly[k]['restart_agreement'] for k in poly if k.startswith('control_english')):.0f}&ndash;99%).</li>
<li><b>The letters follow the typist&rsquo;s hands.</b> 78% of the letters are index-finger keys (R&nbsp;T&nbsp;F&nbsp;V / Y&nbsp;H&nbsp;J&nbsp;N&nbsp;M). No pinky key is used. 73% of the letter pairs inside words switch hands, against 50% when the same letters are shuffled (z&nbsp;=&nbsp;{(kn["observed"]["alternation"]-kn["shuffled_cipher_letters"]["alternation"]["mean"])/kn["shuffled_cipher_letters"]["alternation"]["sd"]:.1f}). Neighbouring keys and same-finger pairs are avoided. A substitution of English would follow the plaintext, not the keyboard.</li>
<li>The repeated &ldquo;words&rdquo; (<code>nvm</code> &times;3, <code>jr</code> &times;2, <code>n</code> &times;2) and families such as <code>xrivj</code>/<code>xrivjivj</code>, <code>jykrtjr</code>/<code>jykrtjrivn</code> look like a made-up language with endings. If the DM had a meaning in mind, it lives in the DM&rsquo;s notes, not in the letters.</li>
</ul></div>
<div class="tiles">
<div class="tile"><div class="v">158 / 30</div><div class="k">letters / words</div></div>
<div class="tile"><div class="v">14</div><div class="k">distinct letters (English &asymp; {eb["distinct_mean"]:.0f})</div></div>
<div class="tile"><div class="v">0.109</div><div class="k">index of coincidence (English {eb["IC_mean"]:.3f})</div></div>
<div class="tile"><div class="v">73% vs 50%</div><div class="k">hand switches: text vs shuffled</div></div>
</div>

<div class="card toc"><div class="label">Contents</div><ol>
<li><a href="#source">Source, threads and people</a></li>
<li><a href="#transcription">Transcription</a></li>
<li><a href="#viz">Visualizer: the text on the keyboard</a></li>
<li><a href="#key">Key table: letters, keys and fingers</a></li>
<li><a href="#stats">Statistics</a></li>
<li><a href="#english">Why no English sits under a substitution</a></li>
<li><a href="#keyboard">The keyboard evidence</a></li>
<li><a href="#deadends">Every hypothesis tested, with scores</a></li>
<li><a href="#tools">Tools: key-phrase encoder/decoder, keystroke analyser, mash generator</a></li>
<li><a href="#open">Open questions and what would change the verdict</a></li>
<li><a href="#credits">Credits and sources</a></li>
<li><a href="#files">Files</a></li>
</ol></div>

<h2 id="source">1. Source, threads and people</h2>
<p>The message is a <b>text post</b>; no image was posted. The two threads were read from browser-saved copies of the Reddit pages supplied with the task. Both are complete: the r/Decoders thread has the post and all 4 comments, and the r/codes crosspost has all 6.
The post text and every comment (author, time, score, parent) were extracted with <code>work/extract_threads.py</code> into <code>src/reddit/*.json</code>.</p>
<ul>
<li><b>OP</b> <a href="https://www.reddit.com/user/JoelTheF0x">u/JoelTheF0x</a> said only that the message was &ldquo;thrown&rdquo; at them in a D&amp;D session. Asked whether the message was expected to be in English, OP answered &ldquo;from what i know yes&rdquo;. OP did not answer the request for more clues or probable words.</li>
<li><a href="https://www.reddit.com/user/YefimShifrin">u/YefimShifrin</a> asked the questions above, cross-posted the text to r/codes and typed out the transcript. They reported that AZdecrypt&rsquo;s polyphonic solver and a monome-dinome idea both failed. They also posted a letter-contact table (<a href="https://imgur.com/a/nxPEjHG">imgur.com/a/nxPEjHG</a>, copied below) and were &ldquo;sceptical about polyphonic substitution, because it tends to produce longer repeating sequences of the same letter.&rdquo;</li>
<li><a href="https://www.reddit.com/user/codewarrior0">u/codewarrior0</a> suggested the ACA <a href="https://www.cryptogram.org/downloads/aca.info/ciphers/KeyPhrase.pdf">Key Phrase cipher</a> (a many-to-one substitution whose key is a 26-letter phrase) and listed the &ldquo;nearly-repeating words&rdquo; they could not explain.</li>
<li><a href="https://www.reddit.com/user/trolley661">u/trolley661</a>: &ldquo;Lots of ms and js. Perhaps it&rsquo;s elvish and your reading it as English&rdquo;.</li>
</ul>
<p>Nobody posted a solution. OP&rsquo;s later activity could not be checked: the Arctic Shift archive returned HTTP 500 and then a cached redirect loop, the Wayback Machine was &ldquo;temporarily offline&rdquo;, and the local index of r/codes posts (to 30&nbsp;Nov&nbsp;2026) has no other post by OP. PullPush was not used.</p>
<p class="small">Not related to the two other D&amp;D items in this collection. <a href="../(unresolved)/old-dnd-cyphers/">Old DnD cyphers</a> (r/Decoders 1xtsgh9) is a pair of ADFGVX-alphabet texts, and the <a href="../vigenere-dnd-campaign/">D&amp;D campaign Vigen&egrave;re</a> (r/codes 1l1j92c) is a multi-key Vigen&egrave;re by u/craigjohnson2121. They have different posters, years, alphabets and texts.</p>
<details open><summary>The r/Decoders thread (original post and all comments)</summary>{TH_DEC}</details>
<details><summary>The r/codes crosspost (all comments)</summary>{TH_COD}</details>
<div class="card"><div class="label">u/YefimShifrin&rsquo;s letter-contact table (imgur album &ldquo;Letter contacts.&rdquo;, 1&nbsp;March&nbsp;2024)</div>
<p class="small">Each column lists the left and right neighbours (<code>_</code> = word edge) of one letter. Copy in <code>src/imgur_nxPEjHG/BRGT9er.jpeg</code>, fetched from <a href="https://i.imgur.com/BRGT9er.jpeg">i.imgur.com/BRGT9er.jpeg</a>.</p>
<img src="src/imgur_nxPEjHG/BRGT9er.jpeg" alt="u/YefimShifrin's letter contact table" style="max-width:260px;width:100%;border:1px solid var(--line)"></div>

<h2 id="transcription">2. Transcription</h2>
<p>Copied character for character from the post body of the saved page. It is identical to u/YefimShifrin&rsquo;s transcript comment and to the r/codes crosspost. Saved as <code>src/ciphertext.txt</code>.</p>
<div class="card"><pre class="ct">{esc(CT)}</pre></div>
<p>Four sentences, with capitals at sentence starts, commas and full stops, like an ordinary paragraph. Uncertain readings: none in the copying itself. One word may hold a typing slip: <code>jykttjr</code> (word&nbsp;4) differs from <code>jykrtjr</code> (word&nbsp;9) only in R&nbsp;&rarr;&nbsp;T, which are neighbouring keys. Both forms are kept, and the solver was also run with the slip &ldquo;fixed&rdquo;.</p>
<details><summary>The 30 words, numbered, with their hand pattern (L = left-hand key, R = right-hand key)</summary>
<div class="scroll"><table><tr><th class="num">#</th><th>word</th><th class="num">len</th><th>hands</th></tr>{wt}</table></div></details>

<h2 id="viz">3. Visualizer: the text on the keyboard</h2>
<p>Each letter is coloured by the hand that types it on QWERTY (<span style="color:var(--L)"><b>left</b></span> / <span style="color:var(--R)"><b>right</b></span>), with its finger underneath (Li = left index, Rm = right middle, &hellip;). Hover over or tap a letter to light up its key and every other copy of it. Click a word to watch it typed on the keyboard, with the keystroke order numbered.</p>
<div class="card">
<label class="small"><input type="checkbox" id="showf" checked> show finger labels</label>
<div id="vtext"></div>
<div class="kb" id="kb"></div>
<div id="vinfo" class="small">Hover over a letter or click a word.</div>
</div>
<figure class="card" style="margin:12px 0"><img src="img/keyboard_heatmap.png" alt="Letter counts of the note drawn on a QWERTY keyboard" style="width:100%;max-width:900px"><figcaption class="small">Letter counts on the keyboard (<code>work/make_keyboard_figure.py</code>). Only W&nbsp;E&nbsp;R&nbsp;T&nbsp;Y&nbsp;I, F&nbsp;H&nbsp;J&nbsp;K and X&nbsp;V&nbsp;N&nbsp;M are used. The 12 unused keys include every little-finger key (Q&nbsp;A&nbsp;Z&nbsp;P) and the right ring-finger keys O&nbsp;L.</figcaption></figure>

<h2 id="key">4. Key table: letters, keys and fingers</h2>
<p>There is no cipher key to print, because no letter-for-letter key reads as language (section&nbsp;6). The table that does explain the letters is the keyboard: each letter &rarr; key, hand and finger, and each finger &rarr; letters.</p>
<div class="grid2" style="display:grid;grid-template-columns:1fr 1fr;gap:14px">
<div class="card scroll"><div class="label">Letter &rarr; count and key (all 14 letters used)</div>
<table><tr><th>letter</th><th class="num">n</th><th class="num">share</th><th>row</th><th>hand</th><th>finger</th></tr>{freq_rows}</table></div>
<div class="card scroll"><div class="label">The 12 letters never used</div>
<table><tr><th>letter</th><th>row</th><th>hand</th><th>finger</th></tr>{absent_rows}</table></div></div>
<div class="card scroll"><div class="label">Finger &rarr; letters (touch-typing assignment)</div>
<table><tr><th>finger</th><th>its keys</th><th>used (count)</th><th>unused</th><th class="num">letters</th><th class="num">share</th></tr>{finger_rows}</table>
<p class="small">The two index fingers type {100*ks["cipher"]["index_finger_share"]:.0f}% of the letters. In English text they type about {100*ksr["english_plain"]["mean"]:.0f}%, and English under a random substitution reaches the text&rsquo;s value in {ksr["p_subst_ge_cipher"]*2000:.0f} of 2,000 trials (<code>results/keyboard_stats.json</code>).</p></div>

<h2 id="stats">5. Statistics</h2>
<div class="grid2" style="display:grid;grid-template-columns:1fr 1fr;gap:14px">
<div class="card"><div class="label">Basic counts</div>
<ul><li>158 letters in 30 words (mean word length 5.3).</li>
<li>14 distinct letters. English windows of 158 letters use {eb["distinct_mean"]:.1f} on average, and only {eb["n_with_distinct_le_14"]} of 5,000 used 14 or fewer.</li>
<li>Index of coincidence 0.109. English windows: mean {eb["IC_mean"]:.3f}. The {eb["n_with_IC_ge_obs"]} of 5,000 windows at 0.109 or above are junk stretches of the corpus (IC 0.57&ndash;0.68, &ldquo;words&rdquo; 11&ndash;17 letters long), not prose.</li>
<li>The top six letters (v&nbsp;m&nbsp;r&nbsp;j&nbsp;x&nbsp;n) cover 77% of the text. English&rsquo;s top six cover about 51%.</li></ul>
<table><tr><th>word length</th>{"".join(f"<th class='num'>{L}</th>" for L in range(1, 11))}</tr><tr><td>words</td>{wl_row}</tr></table></div>
<div class="card"><div class="label">Near-repeating word families (u/codewarrior0&rsquo;s puzzle)</div>
<table><tr><th>stem</th><th>words (hand pattern; count)</th></tr>{fam_rows}</table>
<p class="small">On their own these prove nothing, since English has families too (bring/bringing), and a many-to-one key makes different words look more alike. But no plaintext was found behind them (section&nbsp;6), and they fit someone inventing words: reuse a stem, add an ending (<code>-ivn</code>, <code>-ivj</code>, <code>-j</code>, <code>-x</code>, <code>-jr</code>). Note <code>xmrwmvmx jr</code> (two words, sentence&nbsp;3) against <code>Xmrwmvmxjr</code> (one word, sentence&nbsp;4).</p></div></div>
<div class="card scroll"><div class="label">Letter contacts within words (row = first letter, column = second; &#9251; = word edge; 5+ highlighted)</div>{ctab}
<p class="small">The pattern is rigid: <code>n</code> is followed only by <code>v</code> (8&times;) or a word end; <code>i</code> only by <code>v</code> (5&times;); <code>y</code> only by <code>k</code> (3&times;); <code>w</code> by <code>m</code> 5 times out of 6; and <code>vm</code> occurs 16 times. Almost all of these switch hands: index finger to index finger (V&ndash;M, N&ndash;V, M&ndash;R, J&ndash;R, T&ndash;J), or a middle or ring finger to the other hand&rsquo;s index (I&rarr;V, W&rarr;M). The exception, Y&rarr;K, is a same-hand roll from the right index to the right middle finger.</p></div>

<h2 id="english">6. Why no English sits under a substitution</h2>
<h3>6.1 One-to-one keys are impossible</h3>
<p>A one-to-one substitution (Caesar, Atbash, keyword alphabet, any monoalphabetic key) keeps the index of coincidence and the number of distinct letters of its plaintext. English gives about 0.067 and 21 letters, not 0.109 and 14. Polyalphabetic ciphers (Vigen&egrave;re and relatives) only push the IC <i>down</i>. Homophonic ciphers add symbols and also lower it. The only letter-for-letter family left is <b>many-to-one</b>: several plaintext letters share one cipher letter, as in the ACA Key Phrase cipher that u/codewarrior0 suggested.</p>
<h3>6.2 The many-to-one (polyphonic / Key Phrase) solver</h3>
<p><code>work/polysolve.c</code> anneals one plaintext letter per position, under the rule that each plaintext letter always maps to the same cipher letter. It scores with Jarl Van Eycke&rsquo;s AZdecrypt English 5-gram table with word spaces (<code>5-grams_english+spaces_jarlve_reddit_v1912</code>). Each text got 40 restarts &times; 5 million moves. Test texts are 158-letter windows of English (or German) prose with word breaks, put through random 14-letter many-to-one keys.
&ldquo;Coverage&rdquo; = share of output words found in the top 30,000 English words; &ldquo;agreement&rdquo; = share of letters on which the two best different restarts agree. Run: <code>work/run_polyphonic.py</code>, results <code>results/polyphonic_summary.json</code> (scores only, no candidate texts).</p>
<div class="card scroll"><table><tr><th>input</th><th class="num">best 5-gram score</th><th class="num">coverage</th><th class="num">agreement</th><th class="num">accuracy</th></tr>{prows}</table></div>
<p>On English test texts the solver recovers {100*ea_lo:.0f}&ndash;{100*ea_hi:.0f}% of the letters, scores {e_lo:.0f}&ndash;{e_hi:.0f} and covers {100*ec_lo:.0f}&ndash;{100*ec_hi:.0f}% of words. The D&amp;D text reaches only {real["best_score"]:.0f}: {cmp_txt}. Its best output covers {100*real["coverage_best"]:.0f}% of words with dictionary words, mostly short ones, and its restarts disagree on {100-100*real["restart_agreement"]:.0f}% of the letters. Reversing the text or its words, reversing the word order, and fixing the possible slip change nothing. The Key Phrase cipher is a special case of this search, so it is covered too. This matches u/YefimShifrin&rsquo;s negative result with AZdecrypt&rsquo;s polyphonic solver.</p>
<h3>6.3 Monome-dinome (straddling checkerboard)</h3>
<p>u/YefimShifrin also suspected digraphs. Six letters (t&nbsp;k&nbsp;w&nbsp;i&nbsp;y&nbsp;f) never end a word, which is how the row prefixes of a letter-checkerboard behave. Parsed that way, though, the tokens still have an English-impossible profile:</p>
<div class="card scroll"><table><tr><th>prefix letters</th><th class="num">tokens</th><th class="num">distinct</th><th class="num">IC</th><th class="num">top-6 share</th></tr>{md_rows}</table>
<p class="small">English: IC &asymp; 0.067, top-6 share &asymp; 51%. Every parse leaves the same six letters covering about 78% of the tokens, so a checkerboard would still need a many-to-one layer on top, which section&nbsp;6.2 rules out.</p></div>

<h2 id="keyboard">7. The keyboard evidence</h2>
<p>The tests compare the order of the letters with two nulls (<code>work/keyboard_nulls.py</code>, 5,000 trials each, <code>results/keyboard_nulls.json</code>):
(A) the same 158 letters shuffled over the same word lengths, which keeps the letter set and tests only the order;
(B) 158-letter English windows through random many-to-one keys onto <i>the same 14 letters</i>, which is what a Key Phrase cipher that happened to use these letters would look like.
All bigrams are counted inside words.</p>
<div class="card scroll"><table><tr><th>feature</th><th class="num">D&amp;D text</th><th class="num">(A) shuffled: mean &plusmn; sd</th><th class="num">z</th><th class="num">p (A)</th><th class="num">(B) English via key</th><th class="num">p (B)</th></tr>{knrows}</table>
<p class="small">p = share of null trials at least as extreme as the text, in the direction of the effect. &ldquo;&lt;&nbsp;0.0002&rdquo; = none of 5,000.</p></div>
<p>Typed pseudo-words show exactly this profile. The typist alternates hands, avoids making one finger hit two keys in a row, avoids neighbouring keys, and leans on the index fingers. Of the {NB} letter pairs inside words, {round(kn["observed"]["index_to_index_cross_hand"]*NB)} go from one index finger straight to the other (V&ndash;M &times;16, N&ndash;V &times;8, M&ndash;R &times;8, J&ndash;R &times;7 &hellip;). Under a cipher the order of the letters comes from the plaintext, so it is unrelated to where the keys sit (null B). The same profile turned up in earlier keyboard-mash &ldquo;ciphers&rdquo; in this collection: <a href="../callenification-substitution-cipher/">u/callenification&rsquo;s home-row grid</a> and <a href="../alternating-caps-keyboard-smash/">the alternating-caps smash</a>. Here the typist kept to the index fingers on all three rows instead of the home row.</p>
<p>A layout mix-up cannot produce it either. Dvorak, Colemak, mirrored or shifted QWERTY are one-to-one remappings, so section&nbsp;6.1 already excludes them, and they decode to nothing (table below).</p>

<h2 id="deadends">8. Every hypothesis tested, with scores</h2>
<div class="card scroll"><table><tr><th>hypothesis</th><th>test</th><th>result</th></tr>
<tr><td>Caesar (25 shifts), Atbash</td><td>dictionary coverage of decoded words (top 30k words; 1&ndash;2-letter words limited to a short list)</td><td>best {bij_best[0][0]}: {100*bij_best[0][1]:.0f}% (5 short words); IC argument excludes them anyway</td></tr>
<tr><td>QWERTY row shifts &plusmn;1&hellip;9, left-right mirror, QWERTY&harr;Dvorak, QWERTY&harr;Colemak</td><td>same coverage test</td><td>all &le; {100*max(v for k, v in bij.items() if not k.startswith(("Caesar", "Atbash"))):.0f}%; one-to-one, so excluded by the IC</td></tr>
<tr><td>Vigen&egrave;re / Beaufort / any polyalphabetic</td><td>IC</td><td>polyalphabetic encryption lowers the IC; 0.109 is far above English</td></tr>
<tr><td>Homophonic substitution</td><td>alphabet size, IC</td><td>would need <i>more</i> than 26 symbols and a lower IC; the text has 14 and 0.109</td></tr>
<tr><td>Many-to-one / ACA Key Phrase</td><td>polyphonic annealer, 40&times;5M, vs controls</td><td>{real["best_score"]:.0f} vs English {e_lo:.0f}&ndash;{e_hi:.0f}, German {g_lo:.0f}&ndash;{g_hi:.0f}, mash {m_lo:.0f}&ndash;{m_hi:.0f}, shuffled {n_lo:.0f}&ndash;{n_hi:.0f}; {100*real["coverage_best"]:.0f}% coverage; restarts disagree</td></tr>
<tr><td>Same, text reversed / words reversed / word order reversed / slip fixed</td><td>same</td><td>{poly["real_reversed"]["best_score"]:.0f} / {poly["real_words_reversed"]["best_score"]:.0f} / {poly["real_word_order_reversed"]["best_score"]:.0f} / {poly["real_typo_fixed(jykttjr->jykrtjr)"]["best_score"]:.0f}: no gain</td></tr>
<tr><td>Monome-dinome (letter checkerboard)</td><td>token statistics for 4 prefix sets</td><td>IC 0.104&ndash;0.109, top-6 share 77&ndash;79%: still not English</td></tr>
<tr><td>Fantasy alphabets (Dethek, Espruar, Davek, Iokharic, Thorass, Futhark, Tengwar, Daedric, pigpen&hellip;)</td><td>applicability</td><td>not applicable: the message is ordinary typed Latin letters with capitals and punctuation, and no glyphs were posted. A transliteration from a script would not carry a typist&rsquo;s hand rhythm.</td></tr>
<tr><td>Acrostics: capitals, first or last letters of words</td><td>inspection</td><td>capitals {CAPS}; first letters {FIRSTS}; last letters {''.join(w[-1] for w in words).upper()}: nothing</td></tr>
<tr><td>Exact text online (published module or puzzle)</td><td>web search for the distinctive words</td><td>no hits</td></tr>
</table></div>

<h2 id="tools">9. Tools</h2>
<h3>9.1 Key Phrase (many-to-one) encoder / decoder</h3>
<p>The ACA Key Phrase cipher writes a 26-letter phrase under A&ndash;Z. Plaintext A becomes the phrase&rsquo;s 1st letter, B its 2nd, and so on, and word breaks are kept. Repeated letters in the phrase make it many-to-one, which is why the decoder can only list <i>candidates</i> for each cipher letter. Enter a phrase to encrypt your own text, or to see what a phrase would allow the D&amp;D text to say.</p>
<div class="card">
<label class="small">Key phrase (letters only; the first 26 are used)</label><input type="text" id="kp" value="the quick red dragon hoards gold">
<div id="kpinfo" class="small"></div>
<label class="small">Plaintext to encrypt</label><textarea id="kpin" rows="2">Meet the dwarf at the old bridge at midnight.</textarea>
<button id="kpenc">Encrypt</button><div class="outbox" id="kpout"></div>
<label class="small">Ciphertext to decode (candidates per letter shown under it; &ldquo;?&rdquo; = letter not in the phrase)</label><textarea id="kpct" rows="2">{esc(CT)}</textarea>
<button id="kpdec">Show candidates</button><div id="kpdecout" style="margin-top:6px"></div>
</div>
<h3>9.2 Keystroke analyser</h3>
<p>Paste any text. The analyser measures how often letter pairs switch hands, hit the same finger or hit neighbouring keys, and the index-finger share. It compares each with 2,000 shuffles of the same letters (the null A of section&nbsp;7). English prose stays near the shuffled values; typed gibberish does not.</p>
<div class="card"><textarea id="anin" rows="3">{esc(CT)}</textarea><button id="anbtn">Analyse</button> <button id="anen">Try an English sample</button><div id="anout"></div></div>
<h3>9.3 Mash generator</h3>
<p>A three-rule model: switch hands 73% of the time, then pick a key on that hand with the note&rsquo;s own key frequencies. Word lengths are copied from the note. The output looks very much like the note, which is the point.</p>
<div class="card"><button id="gen">Generate a paragraph</button><div class="outbox" id="genout"></div></div>

<h2 id="open">10. Open questions and what would change the verdict</h2>
<ul>
<li><b>Ask the DM.</b> Tabletop DMs often hand out &ldquo;Elvish&rdquo; or &ldquo;Draconic&rdquo; notes that are typed gibberish, with the English kept for players whose characters speak the language. If this one has a meaning, it is word-for-word in the DM&rsquo;s head: the repeated words (<code>nvm</code> &times;3, <code>jr</code> &times;2, <code>n</code> &times;2) would then stand for frequent words such as &ldquo;the&rdquo;, &ldquo;of&rdquo; and &ldquo;a&rdquo;, but 30 words are far too few to rebuild such a vocabulary.</li>
<li>The verdict would change if the DM or OP produced a key or method that turns these 158 letters into English, or another longer note in the same style (a word-level code could then be attacked by aligning repeats).</li>
<li>Not checked: OP&rsquo;s later posts or comments (Arctic Shift and Wayback were down on the day of writing).</li>
</ul>

<h2 id="credits">11. Credits and sources</h2>
<ul>
<li>Post: <a href="https://www.reddit.com/r/Decoders/comments/1b0v9an/i_have_no_clue_if_this_is_solvable_but_i_got/">r/Decoders 1b0v9an</a>, &ldquo;i have no clue if this is solvable but i got thrown this in a dnd session pls help&rdquo;, <a href="https://www.reddit.com/user/JoelTheF0x">u/JoelTheF0x</a>, 2024-02-26 22:42 UTC.</li>
<li>Crosspost: <a href="https://www.reddit.com/r/codes/comments/1b2wble/interesting_case_from_rdecoders_dnd_cipher/">r/codes 1b2wble</a>, &ldquo;Interesting case from r/Decoders. DnD cipher.&rdquo;, <a href="https://www.reddit.com/user/YefimShifrin">u/YefimShifrin</a>, 2024-02-29 09:26 UTC, flair Unsolved.</li>
<li>Commenters: <a href="https://www.reddit.com/user/YefimShifrin">u/YefimShifrin</a> (transcript, AZdecrypt polyphonic and monome-dinome attempts, <a href="https://imgur.com/a/nxPEjHG">letter-contact table</a>), <a href="https://www.reddit.com/user/codewarrior0">u/codewarrior0</a> (Key Phrase suggestion; near-repeating words), <a href="https://www.reddit.com/user/trolley661">u/trolley661</a> (&ldquo;lots of ms and js&rdquo;), u/AutoModerator.</li>
<li>ACA, <a href="https://www.cryptogram.org/downloads/aca.info/ciphers/KeyPhrase.pdf">Key Phrase cipher description</a>.</li>
<li>Jarl Van Eycke, AZdecrypt: English 5-gram table with spaces <code>5-grams_english+spaces_jarlve_reddit_v1912</code> (scoring for the polyphonic solver).</li>
<li>Peter Norvig, <a href="https://norvig.com/ngrams/count_1w.txt">count_1w.txt</a> (top 30,000 words for the coverage measure).</li>
<li>Control texts: English encyclopedia-style prose and a German corpus kept from earlier reports in this collection (<code>random-email-i-received/work/en_corpus.txt</code>, <code>preisaufgabe-1875-prize-cipher/work/de_corpus.txt</code>).</li>
</ul>

<h2 id="files">12. Files</h2>
<ul class="small">
<li><code>src/ciphertext.txt</code> &mdash; the message; <code>src/reddit/decoders_1b0v9an.json</code>, <code>src/reddit/codes_1b2wble.json</code> &mdash; post text and all comments extracted from the saved pages; <code>src/imgur_nxPEjHG/BRGT9er.jpeg</code> &mdash; u/YefimShifrin&rsquo;s contact table.</li>
<li><code>work/extract_threads.py</code> (thread extraction), <code>work/polysolve.c</code> (many-to-one annealer), <code>work/make_controls.py</code>, <code>work/run_polyphonic.py</code> (solver runs, controls, nulls), <code>work/keyboard_stats.py</code>, <code>work/keyboard_nulls.py</code> (keyboard tests), <code>work/deadends.py</code> (IC baselines, layout remaps, checkerboard parses), <code>work/make_keyboard_figure.py</code>, <code>work/build_report.py</code> (this page).</li>
<li><code>results/polyphonic_summary.json</code>, <code>results/keyboard_stats.json</code>, <code>results/keyboard_nulls.json</code>, <code>results/deadends.json</code>; <code>img/keyboard_heatmap.png</code>.</li>
</ul>
</main>
<script>
const D = {data_js};
const ROWS=['qwertyuiop','asdfghjkl','zxcvbnm'], LEFT=new Set('qwertasdfgzxcvb'.split(''));
const FS={{0:'Lp',1:'Lr',2:'Lm',3:'Li',4:'Li',5:'Ri',6:'Ri',7:'Rm',8:'Rr',9:'Rp'}};
const FN={{0:'left little',1:'left ring',2:'left middle',3:'left index',4:'left index',5:'right index',6:'right index',7:'right middle',8:'right ring',9:'right little'}};
const POS={{}}; ROWS.forEach((r,ri)=>[...r].forEach((c,i)=>POS[c]=[ri,i]));
const FING=c=>POS[c]?POS[c][1]:-1;
// ---- visualizer
const vt=document.getElementById('vtext'), kb=document.getElementById('kb'), vinfo=document.getElementById('vinfo');
ROWS.forEach((r,ri)=>{{const row=document.createElement('div');row.className='row';row.style.marginLeft=(ri*16+(ri==2?16:0))+'px';
 [...r].forEach(c=>{{const k=document.createElement('div');k.className='key'+(D.counts[c]?(LEFT.has(c)?' L':' R'):'');k.id='k_'+c;k.innerHTML=c.toUpperCase()+'<small>'+(D.counts[c]||'')+'</small><span class="ord"></span>';row.appendChild(k);}});kb.appendChild(row);}});
let wi=0;
D.ct.split(/\\s+/).forEach(tok=>{{const w=document.createElement('span');w.className='w';w.dataset.i=wi++;
 [...tok].forEach(ch=>{{const s=document.createElement('span');const c=ch.toLowerCase();
  if(/[a-z]/.test(c)){{s.className='c '+(LEFT.has(c)?'L':'R');s.dataset.c=c;s.innerHTML=ch+'<span class="f">'+FS[FING(c)]+'</span>';}}
  else{{s.className='c p';s.textContent=ch;}} w.appendChild(s);}});
 vt.appendChild(w);}});
function clearHL(){{document.querySelectorAll('.c.hl').forEach(e=>e.classList.remove('hl'));document.querySelectorAll('.key.on').forEach(e=>{{e.classList.remove('on');e.querySelector('.ord').textContent='';}});}}
vt.addEventListener('mouseover',e=>{{const t=e.target.closest('.c');if(!t||!t.dataset.c)return;clearHL();const c=t.dataset.c;
 document.querySelectorAll('.c[data-c="'+c+'"]').forEach(x=>x.classList.add('hl'));document.getElementById('k_'+c).classList.add('on');
 vinfo.innerHTML='<b>'+c+'</b>: '+D.counts[c]+' of 158 letters &middot; '+['top','home','bottom'][POS[c][0]]+' row &middot; '+FN[FING(c)]+' finger';}});
vt.addEventListener('click',e=>{{const w=e.target.closest('.w');if(!w)return;clearHL();document.querySelectorAll('.w.sel').forEach(x=>x.classList.remove('sel'));w.classList.add('sel');
 const cs=[...w.querySelectorAll('.c[data-c]')].map(x=>x.dataset.c);const ords={{}};cs.forEach((c,i)=>{{(ords[c]=ords[c]||[]).push(i+1);}});
 Object.keys(ords).forEach(c=>{{const k=document.getElementById('k_'+c);k.classList.add('on');k.querySelector('.ord').textContent=ords[c].join(',');}});
 let sw=0;for(let i=1;i<cs.length;i++)if(LEFT.has(cs[i])!=LEFT.has(cs[i-1]))sw++;
 vinfo.innerHTML='<b>'+cs.join('')+'</b> &middot; hands '+cs.map(c=>LEFT.has(c)?'L':'R').join('')+' &middot; fingers '+cs.map(c=>FS[FING(c)]).join(' ')+' &middot; '+sw+' of '+Math.max(0,cs.length-1)+' pairs switch hands';}});
document.getElementById('showf').addEventListener('change',e=>vt.classList.toggle('nof',!e.target.checked));
// ---- key phrase
const AB='abcdefghijklmnopqrstuvwxyz';
function phrase(){{const p=document.getElementById('kp').value.toLowerCase().replace(/[^a-z]/g,'');return p;}}
function kpInfo(){{const p=phrase();const el=document.getElementById('kpinfo');
 if(p.length<26){{el.textContent='Phrase has '+p.length+' letters; 26 are needed.';return null;}}
 const k=p.slice(0,26);const inv={{}};[...k].forEach((c,i)=>{{(inv[c]=inv[c]||[]).push(AB[i]);}});
 el.innerHTML='Plain&nbsp;&nbsp;'+AB+'<br>Cipher '+k+'<br>'+Object.keys(inv).length+' distinct cipher letters';el.style.fontFamily='var(--mono)';return {{k,inv}};}}
document.getElementById('kp').addEventListener('input',kpInfo);
document.getElementById('kpenc').onclick=()=>{{const K=kpInfo();if(!K)return;const t=document.getElementById('kpin').value;
 document.getElementById('kpout').textContent=[...t].map(ch=>{{const c=ch.toLowerCase();const i=AB.indexOf(c);if(i<0)return ch;const o=K.k[i];return ch==c?o:o.toUpperCase();}}).join('');}};
document.getElementById('kpdec').onclick=()=>{{const K=kpInfo();if(!K)return;const t=document.getElementById('kpct').value;const out=document.getElementById('kpdecout');out.innerHTML='';
 [...t].forEach(ch=>{{const c=ch.toLowerCase();const s=document.createElement('span');s.className='il';
  if(/[a-z]/.test(c)){{const cand=K.inv[c]||['?'];s.innerHTML='<div class="t">'+ch+'</div><div class="b">'+cand.join('<br>')+'</div>';}}
  else s.innerHTML='<div class="t">'+(ch==' '?'&nbsp;&nbsp;':ch)+'</div>';out.appendChild(s);}});}};
kpInfo();
// ---- analyser
function feats(ws){{let n=0,alt=0,sf=0,adj=0,idx=0,L=0;
 const ADJ=(a,b)=>{{const [r1,c1]=POS[a],[r2,c2]=POS[b];const x1=c1+0.25*r1+(r1==2?0.25:0),x2=c2+0.25*r2+(r2==2?0.25:0);return a!=b&&Math.abs(r1-r2)<=1&&Math.abs(x1-x2)<=1;}};
 ws.forEach(w=>{{for(const c of w){{L++;if([3,4,5,6].includes(FING(c)))idx++;}}
  for(let i=1;i<w.length;i++){{const a=w[i-1],b=w[i];n++;if(LEFT.has(a)!=LEFT.has(b))alt++;if(FS[FING(a)]==FS[FING(b)]&&a!=b)sf++;if(ADJ(a,b))adj++;}}}});
 return {{alt:alt/n,sf:sf/n,adj:adj/n,idx:idx/L,n,L}};}}
function analyse(text){{const ws=(text.toLowerCase().match(/[a-z]+/g)||[]);if(ws.length<3)return '<p>Need more text.</p>';
 const o=feats(ws);const letters=ws.join('').split('');const lens=ws.map(w=>w.length);const keys=['alt','sf','adj'];const acc={{alt:[],sf:[],adj:[]}};
 for(let t=0;t<2000;t++){{for(let i=letters.length-1;i>0;i--){{const j=Math.floor(Math.random()*(i+1));[letters[i],letters[j]]=[letters[j],letters[i]];}}
  let p=0;const sw=lens.map(L=>{{const s=letters.slice(p,p+L).join('');p+=L;return s;}});const f=feats(sw);keys.forEach(k=>acc[k].push(f[k]));}}
 const cnt={{}};letters.forEach(c=>cnt[c]=(cnt[c]||0)+1);const N=letters.length;let ic=0;Object.values(cnt).forEach(v=>ic+=v*(v-1));ic/=N*(N-1);
 const lab={{alt:'pairs switching hands',sf:'same finger, different keys',adj:'neighbouring keys'}};
 let h='<table><tr><th>feature</th><th class="num">text</th><th class="num">shuffled mean &plusmn; sd</th><th class="num">z</th></tr>';
 keys.forEach(k=>{{const a=acc[k];const m=a.reduce((x,y)=>x+y,0)/a.length;const sd=Math.sqrt(a.reduce((x,y)=>x+(y-m)*(y-m),0)/a.length);
  h+='<tr><td>'+lab[k]+'</td><td class="num">'+(100*o[k]).toFixed(1)+'%</td><td class="num">'+(100*m).toFixed(1)+'% &plusmn; '+(100*sd).toFixed(1)+'</td><td class="num">'+(sd?((o[k]-m)/sd).toFixed(1):'')+'</td></tr>';}});
 h+='</table><p class="small">'+N+' letters, '+Object.keys(cnt).length+' distinct, IC '+ic.toFixed(3)+', index-finger share '+(100*o.idx).toFixed(0)+'% (English prose about 41%). |z| above 3 on the hand-switch row means the order follows the keyboard.</p>';return h;}}
document.getElementById('anbtn').onclick=()=>document.getElementById('anout').innerHTML=analyse(document.getElementById('anin').value);
document.getElementById('anen').onclick=()=>{{document.getElementById('anin').value='The old map showed a narrow path through the mountains, and the dwarves said that the gate would open only when the moon was full and the river ran silent.';document.getElementById('anout').innerHTML=analyse(document.getElementById('anin').value);}};
// ---- mash generator
document.getElementById('gen').onclick=()=>{{const Lk=Object.keys(D.counts).filter(c=>LEFT.has(c)),Rk=Object.keys(D.counts).filter(c=>!LEFT.has(c));
 const pick=a=>{{const tot=a.reduce((s,c)=>s+D.counts[c],0);let r=Math.random()*tot;for(const c of a){{r-=D.counts[c];if(r<=0)return c;}}return a[a.length-1];}};
 const lens=D.ct.split(/\\s+/).map(w=>w.replace(/[^A-Za-z]/g,'').length);let hand=Math.random()<.5;let out=[];
 lens.forEach((L,i)=>{{let w='';for(let j=0;j<L;j++){{if(j>0&&Math.random()<.73)hand=!hand;else if(j==0)hand=Math.random()<.5;w+=pick(hand?Lk:Rk);}}
  if(i==0||/[.]$/.test(D.ct.split(/\\s+/)[i-1]))w=w[0].toUpperCase()+w.slice(1);const orig=D.ct.split(/\\s+/)[i];out.push(w+(/[.,]$/.test(orig)?orig.slice(-1):''));}});
 document.getElementById('genout').textContent=out.join(' ');}};
document.getElementById('kpenc').click();document.getElementById('anbtn').click();document.getElementById('gen').click();
</script>
</body></html>
'''
open(os.path.join(ROOT, 'index.html'), 'w').write(HTML)
print('wrote index.html', len(HTML))
