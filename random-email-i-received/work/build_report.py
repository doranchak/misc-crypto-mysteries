"""Build ../index.html from results.json + samples.py.

Run: /opt/homebrew/bin/python3.11 build_report.py   (after analyze.py)
"""
import base64, html, json, os, re, sys
from collections import Counter
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from samples import SAMPLES, OTHER_VARIANTS, ATTACHMENT_DECODES

R = json.load(open(os.path.join(HERE, "results.json")))
A = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
esc = html.escape

# ------------------------------------------------ trigram table for the in-page workbench
from corpus import load_clean
x = np.frombuffer("".join(load_clean()).encode(), dtype=np.uint8).astype(np.int64) - 65
tri = x[:-2] * 676 + x[1:-1] * 26 + x[2:]
tc = np.bincount(tri, minlength=17576).astype(np.float64)
lp = np.log10((tc + 0.01) / (tc.sum() + 0.01 * 17576))
lo, hi = float(lp.min()), float(lp.max())
qt = np.round((lp - lo) / (hi - lo) * 255).astype(np.uint8)
lpq = lo + qt / 255 * (hi - lo)
def tscore(a):
    return float(lpq[a[:-2] * 676 + a[1:-1] * 26 + a[2:]].mean())
rng = np.random.default_rng(5)
n = 96
en_s = np.array([tscore(x[i:i + n]) for i in rng.integers(0, len(x) - n, 4000)])
rd_s = np.array([tscore(rng.integers(0, 26, n)) for _ in range(4000)])
TRI = dict(b64=base64.b64encode(qt.tobytes()).decode(), lo=lo, hi=hi, en=float(en_s.mean()), rand=float(rd_s.mean()),
           en5=float(np.percentile(en_s, 5)), en95=float(np.percentile(en_s, 95)),
           rand5=float(np.percentile(rd_s, 5)), rand95=float(np.percentile(rd_s, 95)))

# ------------------------------------------------ data for the charts
def fmtp(p):
    if p == 0:
        return "0"
    if p < 1e-3:
        m, e = f"{p:.1e}".split("e")
        return f"{m}×10<sup>{int(e)}</sup>"
    return f"{p:.3f}" if p < 0.1 else f"{p:.2f}"

def pct(v):
    return f"{100 * v:.0f}%"

ours = SAMPLES[0]
fp = R["fingerprint"]
ic = R["ic"]
CH = dict(
    letters=dict(cats=list(A), counts=fp["letter_counts"], expected=fp["letters_total"] / 26),
    digits=dict(cats=[str(d) for d in range(10)], counts=fp["digit_counts"], expected=fp["digits_total"] / 10),
    wordlen=dict(cats=[str(k) for k in range(1, 13)],
                 spam=[R["pool_wordlen_counts"].get(str(k), 0) / R["pool_words"] for k in range(1, 13)],
                 english=[R["english_len_dist"].get(str(k), 0) for k in range(1, 13)]),
    ic=dict(x=[round(0.02 + 0.002 * (i + 0.5), 4) for i in range(40)],
            en=[v / sum(ic["en_hist"]) for v in ic["en_hist"]],
            rand=[v / sum(ic["rand_hist"]) for v in ic["rand_hist"]], ours=ic["ours"]),
    scan={k: dict(name=v["name"], rows=[dict(p=r["p"], ours=r["ours"], nm=r["null_mean"], nsd=r["null_sd"],
                                             ctl=r["ctl_mean"], solved=r["ctl_solved"], key=r["key"], plain=r["plain"],
                                             pv=r["null_p_ge"]) for r in v["rows"]])
          for k, v in R["period_scan"].items()},
)

# ------------------------------------------------ HTML pieces
def sample_block(s):
    return "\n".join(esc(l) for l in s["text"].split("\n"))

sample_rows = []
for s in R["samples"]:
    tag = " <span class='pill'>this post</span>" if s["id"] == "q39xko" else ""
    if not s["pool"]:
        tag += " <span class='pill grey'>not pooled</span>"
    link = f"<a href='{esc(s['url'])}'>{esc(s['where'])}</a>"
    wl = Counter(s["word_lengths"])
    sample_rows.append(
        f"<tr><td>{esc(s['who'])}{tag}<br><span class='muted small'>{link} · {esc(s['date'])}</span></td>"
        f"<td class='small'>{esc(s['attachment'])}</td>"
        f"<td><pre class='mini'>{sample_block(s)}</pre></td>"
        f"<td class='num'>{s['n_letters']}</td><td class='num'>{'/'.join(map(str, s['words_per_line']))}</td>"
        f"<td class='num'>{min(s['word_lengths'])}–{max(s['word_lengths'])}</td>"
        f"<td class='num'>{s['ic']:.3f}</td><td class='num mono'>{esc(s['missing']) or '–'}</td></tr>")

fp_rows = []
for s in fp["sources"]:
    fp_rows.append(f"<tr><td class='small'>{esc(s['who'])}</td><td>{'template' if s['group']=='template' else 'other layout'}</td>"
                   f"<td class='num'>{s['letters']}</td><td class='num'>{s['M']}</td><td class='num'>{s['digits']}</td><td class='num'>{s['nine']}</td></tr>")

variant_rows = []
for s in OTHER_VARIANTS:
    u = f"<a href='{esc(s['url'])}'>{esc(s['thread'])}</a>" if s["url"] else esc(s["thread"])
    variant_rows.append(f"<tr><td class='small'>{esc(s['who'])}<br><span class='muted'>{u}</span></td><td><pre class='mini'>{esc(s['text'])}</pre></td></tr>")

def attack_row(a):
    prog = (a["ours"] - a["null_mean"]) / (a["ctl_mean"] - a["null_mean"])
    keys = a.get("keys")
    keys = f"{keys:,}" if isinstance(keys, int) else (keys or "")
    solved = f"<br><span class='muted small'>control keys recovered: {pct(a['ctl_solved'])}</span>" if "ctl_solved" in a else ""
    return (f"<tr><td>{esc(a['name'])}<br><span class='muted small'>keys tried: {esc(keys)}</span></td>"
            f"<td class='num'>{a['ours']:.2f}</td><td class='num'>{a['null_mean']:.2f} ± {a['null_sd']:.2f}</td>"
            f"<td class='num'>{fmtp(a['null_p_ge'])}</td><td class='num'>{a['ctl_mean']:.2f}{solved}</td>"
            f"<td class='num'>{pct(max(prog, 0))}</td>"
            f"<td><details><summary>best output</summary><div class='mono small wrap'>{esc(a['best'])}</div></details></td></tr>")
attack_rows = [attack_row(a) for a in R["attacks"]]

scan_best = []
for k, v in R["period_scan"].items():
    for r in v["rows"]:
        prog = (r["ours"] - r["null_mean"]) / (r["ctl_mean"] - r["null_mean"])
        scan_best.append((prog, v["name"], r))
scan_best.sort(key=lambda t: -t[0])
best_prog, best_name, best_r = scan_best[0]
n_tests = len(scan_best)
low_p = sum(1 for _, _, r in scan_best if r["null_p_ge"] <= 0.01)
ctl_solved_12 = min(r["ctl_solved"] for v in R["period_scan"].values() for r in v["rows"] if r["p"] <= 12)

cak_best = min(R["ciphertext_autokey"], key=lambda r: r["null_p_ge"])
ext_rows = "".join(f"<tr><td>{esc(k)}</td><td class='mono wrap'>{esc(v)}</td></tr>" for k, v in R["extractions"].items())

dec = ATTACHMENT_DECODES[0]
url_decoded = base64.b64decode(dec["b64"]).decode().strip()
def defang(u):
    return u.replace("https://", "hxxps://").replace("http://", "hxxp://").replace(".", "[.]")

alt = R["alternation"]
dbl = R["doubles"]
pf = R["playfair"]
chi = R["chi"]

DATA = dict(charts=CH, tri=TRI, ours=ours["text"], b64=dec["b64"])

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>“Random email I received”: Elon Musk spam filler, not a cipher</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--warn:#c2410c;--warn-soft:#fde7d9;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;
--s1:#257de0;--s2:#f47230;--s3:#00b894;--grid:#e7e7e7;--axis:#c2c2c2;--ink2:#666666}}
@media (prefers-color-scheme: dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;--warn-soft:#3a2516;
--s1:#338ced;--s2:#e76624;--s3:#00a888;--grid:#303030;--axis:#474747;--ink2:#9c9c9c}}}}
*{{box-sizing:border-box}} body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1080px;margin:0 auto;padding:0 24px}} header{{padding-top:28px}} main{{padding-bottom:80px}}
h1{{font-size:26px;margin:0 0 4px}} h1 .sub{{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}}
h2{{font-size:20px;margin:0 0 6px}} h3{{font-size:16px;margin:18px 0 4px}} section{{margin-top:36px}} a{{color:var(--accent)}} p{{margin:6px 0 10px}}
.status{{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}}
.plain{{font:600 17px/1.7 var(--mono);background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:8px;padding:14px 20px;margin:12px 0;white-space:pre-wrap}}
.mono{{font-family:var(--mono)}} .muted{{color:var(--muted)}} .small{{font-size:13px}} .wrap{{word-break:break-all;white-space:pre-wrap}}
ul{{margin:6px 0 10px;padding-left:22px}} li{{margin:4px 0}}
.callout{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 18px;margin:12px 0}}
.callout.key{{border-left:5px solid var(--good)}}
table.t{{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);width:100%;font-size:14px}}
table.t th,table.t td{{border-bottom:1px solid var(--line);padding:6px 8px;text-align:left;vertical-align:top}}
table.t th{{background:var(--soft);font-size:12px;color:var(--muted);font-weight:600}}
td.num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
pre.mini{{margin:0;font:13px/1.45 var(--mono);white-space:pre-wrap;word-break:normal;min-width:330px}}
pre.blob{{font:13px/1.5 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px;overflow-x:auto;white-space:pre-wrap;word-break:break-all}}
.pill{{display:inline-block;font-size:11px;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:10px;padding:0 6px;margin-left:4px}}
.pill.grey{{background:var(--soft);color:var(--muted);border-color:var(--line)}}
.scroll{{overflow-x:auto}}
figure.photo{{margin:10px 0}} figure.photo img{{max-width:100%;border:1px solid var(--line);border-radius:8px;background:#fff}} figure.photo figcaption{{font-size:13px;color:var(--muted)}}
.kb{{font:600 15px/1.9 var(--mono);letter-spacing:2px}} .kb .drop{{background:var(--warn-soft);color:var(--warn);border:1px dashed var(--warn);border-radius:4px;padding:0 4px;text-decoration:line-through}}
/* charts */
.chart{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:12px 14px 8px;margin:12px 0;position:relative}}
.chart h3{{margin:0 0 2px;font-size:15px}} .chart .cap{{font-size:13px;color:var(--ink2);margin:0 0 6px}}
.legend{{display:flex;gap:16px;flex-wrap:wrap;font-size:12px;color:var(--ink2);margin:2px 0 4px}}
.legend span{{display:inline-flex;align-items:center;gap:6px}} .legend i{{display:inline-block;width:12px;height:10px;border-radius:2px}} .legend i.ln{{height:2px;width:16px;border-radius:1px}}
.legend i.band{{opacity:.25;height:10px}}
svg text{{fill:var(--ink2);font:11px -apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif}}
svg .grid{{stroke:var(--grid);stroke-width:1}} svg .axis{{stroke:var(--axis);stroke-width:1}}
svg .hit{{fill:transparent;cursor:default}} svg .hit:hover+.mk,svg .mk:hover{{opacity:.75}}
.tip{{position:absolute;pointer-events:none;background:var(--panel);border:1px solid var(--line);border-radius:6px;padding:6px 9px;font-size:12px;box-shadow:0 2px 8px rgba(0,0,0,.15);display:none;z-index:5;min-width:120px}}
.tip b{{font-size:13px;color:var(--ink)}} .tip .row{{display:flex;align-items:center;gap:6px;color:var(--ink2)}} .tip .row i{{width:12px;height:2px;display:inline-block}}
details.tbl summary{{cursor:pointer;font-size:13px;color:var(--muted);margin:4px 0}}
.multiples{{display:grid;grid-template-columns:repeat(auto-fit,minmax(470px,1fr));gap:12px}}
/* tools */
.tool{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:14px 0}}
.tool h3{{margin-top:0}}
.tool textarea,.tool input[type=text]{{width:100%;font:14px/1.5 var(--mono);background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px 10px;resize:vertical}}
.tool input[type=text]{{width:auto;min-width:180px}}
.tool select{{font:14px -apple-system,BlinkMacSystemFont,sans-serif;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:4px 6px}}
.tool button{{font:600 13px -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--soft);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:5px 11px;cursor:pointer;margin:6px 6px 0 0}}
.tool button:hover{{border-color:var(--accent)}}
.tool .out{{font:600 14px/1.6 var(--mono);background:var(--bg);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:6px;padding:8px 14px;margin:10px 0 4px;white-space:pre-wrap;word-break:break-all;min-height:2.2em}}
.row2{{display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin:6px 0}}
.meter{{position:relative;height:26px;background:linear-gradient(90deg,var(--soft),var(--good-soft));border:1px solid var(--line);border-radius:6px;margin:8px 0 2px}}

.meter .bandr{{position:absolute;top:0;bottom:0;background:var(--s2);opacity:.18}} .meter .bande{{position:absolute;top:0;bottom:0;background:var(--s3);opacity:.22}}
.meter .pin{{position:absolute;top:-3px;width:3px;height:30px;background:var(--ink);border-radius:2px}}
.meter .lab{{position:absolute;top:30px;font-size:11px;color:var(--muted);transform:translateX(-50%);white-space:nowrap}}
.meterwrap{{padding-bottom:18px}}
</style>
</head>
<body>
<header>
<h1>“Random email I received”<span class="sub">Posted to r/codes on 7 October 2021 by
<a href="https://www.reddit.com/user/FlagelloFolle/">u/FlagelloFolle</a>:
<a href="https://www.reddit.com/r/codes/comments/q39xko/random_email_i_received/">reddit.com/r/codes/comments/q39xko/random_email_i_received</a></span></h1>
<div class="status">Solved: there is no hidden message. The letters are random filler from a spam tool.</div>
</header>
<main>

<section>
<h2>The email</h2>
<p>The email came from an unknown sender, with an attachment named <span class="mono">Elon Musk Open II3070 .htm</span>
that would not open. The body was these three lines:</p>
<div class="plain">{sample_block(ours)}</div>
<p class="muted small">Line breaks as in the archived post. u/FlagelloFolle thought it looked like a Vigenère cipher but could not find a key.</p>
</section>

<section>
<h2>Answer</h2>
<div class="callout key">
<p><b>It is not a cipher.</b> The email belongs to a spam run that hit many inboxes from 5 to 12 October 2021. The
Elon Musk “.htm” attachment is the scam. In a copy that a reader opened, the file holds one line of HTML that sends the
browser to a fake Elon Musk Bitcoin-giveaway site. The block of capitals is a <b>hash buster</b>: random letters that
make every copy of the spam different, so filters that look for identical messages miss them.</p>
<ul>
<li><b>Same template, different letters.</b> Nine other people posted the same kind of email to r/codes, r/Cipher,
r/ciphers and r/Decoders that week. Each has 1–3 lines of capital-letter “words” that are always 5, 6 or 7 letters long.
The attachment always has the same kind of name (“Elon Musk Open / Sign Up / Register / Info / Project / Page / Club” plus a
code). No two emails share their letters, so there is no common message.</li>
<li><b>The attachment is the payload.</b> Two readers decoded their attachments (u/Starr12 with u/YefimShifrin, and u/jaymera).
Both pointed at the same host, <span class="mono">{esc(defang("musk.btcdonatver.site"))}</span>, with only the number after
<span class="mono">?</span> changing. BleepingComputer had already described the campaign on 19 September 2021.</li>
<li><b>The letters are statistically random.</b> Their letter counts, index of coincidence and letter pairs all
match random letters, not English or any enciphered English. Ten families of classical ciphers were run over the text, each
checked against random-letter nulls and English controls of the same length. None gets more than
{pct(best_prog)} of the way from random-letter scores to English scores.</li>
<li><b>The spam tool has a fingerprint: it never writes M or 9.</b> Across every copy found ({fp['letters_total']:,} letters and
{fp['digits_total']} digits, including other spam layouts from the same weeks) there is <b>no letter M</b> and <b>no digit 9</b>.
For a random-letter generator that is a {fmtp(fp['p_no_M'])} chance for M and {fmtp(fp['p_no_9'])} for 9. One likely cause
is a common off-by-one bug that never picks the last character of each character pool: <span class="mono">9</span> in
<span class="mono">0123456789</span>, and <span class="mono">M</span> in a pool typed in keyboard order,
<span class="mono">QWERTYUIOPASDFGHJKLZXCVBNM</span>. That cause is a guess. The missing letters are certain.</li>
</ul>
</div>
<p>On Reddit, u/Comprehensive_Fee805 replied that such strings are “most likely used to bypass google spam filters” and that the
“.htm” carries a Base64-encoded referral link. u/FlagelloFolle answered “I see, so no treasure”. This page checks that answer.</p>
</section>

<section>
<h2>1. The attachment is the scam</h2>
<p>u/Starr12 received the same kind of email (“Elon Musk Sign Up WS4153.HTM”, 100 bytes) and read the file in a virtual machine.
It held a single line:</p>
<pre class="blob">{esc(dec['html'])}</pre>
<p>When the page loads, <span class="mono">window.atob</span> decodes the Base64 string and the browser goes to</p>
<div class="plain" style="border-left-color:var(--warn)">{esc(defang(url_decoded))}</div>
<p class="small muted">Shown “defanged” (hxxps, [.]) so that it cannot be clicked. Do not visit it. u/jaymera decoded another attachment from the
same run to <span class="mono">{esc(defang("musk.btcdonatver.site/?1411"))}</span>, so the same host appears with a different
number.</p>
<p>BleepingComputer (Lawrence Abrams, <a href="https://www.bleepingcomputer.com/news/security/new-elon-musk-club-crypto-giveaway-scam-promoted-via-email/">“New
‘Elon Musk Club’ crypto giveaway scam promoted via email”</a>, 19 September 2021) describes the same scheme a few weeks earlier, with
attachments named “Elon Musk Club – [id].htm” that “contain a single line of code that uses JavaScript to redirect the browser”.
The site promises Bitcoin to anyone who first sends a small “donation”, and the scammers keep it. The October emails use the same trick with new names
and a new host.</p>
<p>Because the attachment does all the work, the visible text needs no meaning. It only needs to be different in every copy.
That is the job of a <a href="https://en.wikipedia.org/wiki/Hash_buster">hash buster</a> (see also the
<a href="https://cwiki.apache.org/confluence/display/SPAMASSASSIN/HashBuster">SpamAssassin wiki</a>).</p>
<figure class="photo"><img src="img/sibling-email-thesp0nge05.png" alt="Gmail view: no subject, three lines of random capital letters, and an attachment 'Elon Musk Open BI…'">
<figcaption>A sibling email posted by u/TheSp0nge05 to <a href="https://www.reddit.com/r/Cipher/comments/q258m7/just_received_a_strange_mass_email_that_holds/">r/Cipher</a>
on 5 October 2021, with the poster's redactions. It has the same layout: no subject, three lines of 5–7-letter capitals, and an
“Elon Musk Open BI636” attachment.</figcaption></figure>
</section>

<section>
<h2>2. Ten copies of the same template</h2>
<p>The posts were found in the r/codes archive and in links between the threads. Each row is a different recipient's email.
The text in this post is the first row.</p>
<div class="scroll"><table class="t">
<tr><th>Posted by</th><th>Attachment</th><th>Body text</th><th>Letters</th><th>Words per line</th><th>Word lengths</th><th>IC</th><th>Letters absent</th></tr>
{''.join(sample_rows)}
</table></div>
<p class="small muted">“Not pooled”: u/witchlaunc quoted this text as a joke reply in r/ARG without saying where it came from. It fits the template,
including the missing M, but is left out of the totals. IC = index of coincidence. English text is about 0.066 to 0.072; random
letters are 1/26 = 0.038 (or 1/25 = 0.040 with no M).</p>
<ul>
<li><b>Word lengths.</b> All {R['pool_words']} words in the pooled emails are 5, 6 or 7 letters long, in near-equal numbers
({R['pool_wordlen_counts'].get('5',0)} / {R['pool_wordlen_counts'].get('6',0)} / {R['pool_wordlen_counts'].get('7',0)}; χ² p = {R['wordlen_uniform_chi'][1]:.2f}).
In English only {pct(R['english_frac_5to7'])} of words have 5–7 letters. A word-for-word cipher of English (such as a
Vigenère that keeps the spaces) would put 17 words in a row in that range with probability {fmtp(R['p_all17_5to7_english'])}.
The word breaks are drawn by the generator, not taken from a sentence.</li>
<li><b>Lines.</b> Every email has three lines (one screenshot shows one), with 2 to 8 words per line.</li>
<li><b>No shared material.</b> The nine pooled texts share {R['shared_trigrams']['ours']} three-letter sequences between them. Random letters of
the same lengths share {R['shared_trigrams']['null_mean']:.1f} ± {R['shared_trigrams']['null_sd']:.1f} (p = {R['shared_trigrams']['p_ge']:.2f}).
So no repeated key or message shows through.</li>
</ul>
<div class="chart" id="ch-wordlen"><h3>Word lengths: spam bodies against English</h3>
<p class="cap">Share of words by length. The spam uses only 5, 6 and 7 letters, in about equal shares.</p></div>
</section>

<section>
<h2>3. The fingerprint: no M and no 9</h2>
<p>The pooled letters are not quite uniform (χ² against equal frequencies, p = {fmtp(chi['pool_uniform'][1])}). The whole difference
comes from one letter: <b>M never occurs</b>. With M left out, the other 25 letters fit equal frequencies well
(p = {chi['pool_uniform25'][1]:.2f}), and the pooled IC is {ic['pool']:.4f}, almost exactly the 1/25 = 0.0400 expected
from 25 equally likely letters.</p>
<p>The same holds in the other spam layouts posted in those weeks: bodies that mix in digits, short words, or Russian “job vacancy”
lures. It also holds in the attachment codes and in the redirect numbers. None of them contains an M, and none of their digits is a 9.</p>
<div class="multiples">
<div class="chart" id="ch-letters"><h3>Letter counts across every copy ({fp['letters_total']:,} letters)</h3>
<p class="cap">Expected with 26 equally likely letters: {fp['letters_total']/26:.0f} each. M: 0.</p></div>
<div class="chart" id="ch-digits"><h3>Digit counts ({fp['digits_total']} digits)</h3>
<p class="cap">Expected with 10 equally likely digits: {fp['digits_total']/10:.1f} each. 9: 0.</p></div>
</div>
<div class="callout">
<p><b>The odds.</b> If every letter were equally likely, {fp['letters_total']:,} letters with no M would happen with probability
(25/26)<sup>{fp['letters_total']}</sup> = {fmtp(fp['p_no_M'])}. With every digit equally likely, {fp['digits_total']} digits with no 9 would happen with probability
0.9<sup>{fp['digits_total']}</sup> = {fmtp(fp['p_no_9'])}. Digits 0–8 are evenly spread (p = {fp['digits_0to8_chi'][1]:.2f}).</p>
<p><b>A likely mechanism (a guess).</b> A routine such as <span class="mono">pool[random(0, length − 2)]</span>, or
<span class="mono">Math.floor(Math.random() * (length − 1))</span>, never picks the last character of the pool. In an alphabetical pool
that would remove Z, but Z is common here. If the letter pool was typed along the keyboard, M comes last:</p>
<p class="kb">QWERTYUIOP ASDFGHJKL ZXCVBN<span class="drop">M</span> &nbsp;&nbsp; 012345678<span class="drop">9</span></p>
<p>One bug in one tool then explains both gaps. The first characters of each pool, Q and 0, both appear, so it is the last character that is lost and not the first.
Whatever the cause, every copy came from the same generator, and that generator does not write M or 9.</p>
<p class="small muted">This post on its own has no M either. In 96 random letters a given letter is absent only {pct(fp['ours_p_no_M'])} of the time,
but some letter is absent about half the time, so the gap only means something across all the copies together.</p>
</div>
<details class="tbl"><summary>Show the other-layout bodies used for the fingerprint</summary>
<div class="scroll"><table class="t"><tr><th>Source</th><th>Text</th></tr>{''.join(variant_rows)}</table></div></details>
<details class="tbl"><summary>Show the per-source counts</summary>
<div class="scroll"><table class="t"><tr><th>Source</th><th>Layout</th><th>Letters</th><th>M</th><th>Digits</th><th>9</th></tr>{''.join(fp_rows)}</table></div></details>
</section>

<section>
<h2>4. Statistics of this email</h2>
<ul>
<li><b>Index of coincidence</b> {ic['ours']:.4f}. Random letters of this length give {ic['rand_mean']:.4f} ± {ic['rand_sd']:.4f}.
96-letter stretches of English give {ic['en_mean']:.4f} ± {ic['en_sd']:.4f}, and only {round(ic['en_p_le']*20000)} of 20,000 such stretches are as flat
as this text. A simple substitution or a transposition keeps English letter frequencies, so both are ruled out before any key search.</li>
<li><b>Letter frequencies</b> against English: χ² = {chi['ours_english'][0]:.0f}, p = {fmtp(chi['ours_english'][1])}. Against equal frequencies: p = {chi['ours_uniform'][1]:.2f}.</li>
<li><b>Not keyboard mashing.</b> {alt['ours']} of {alt['pairs']} adjacent letter pairs switch hands on a QWERTY keyboard. Shuffles of the same letters give
{alt['shuffle_mean']:.1f} ± {alt['shuffle_sd']:.1f}. Text mashed out by hand switches hands much more often, and it rarely uses Q, Z, P or A,
which all occur here. A program made these letters.</li>
<li><b>Not Playfair.</b> Read in pairs, the text contains the pairs {', '.join(pf['pairs'])}, and a Playfair cipher never writes a pair of identical
letters. The text also uses J, which most 5×5 squares drop.</li>
<li><b>Doubled letters</b> inside words: {dbl['ours']} in {dbl['ours_pairs']} adjacent pairs (random: {dbl['ours_pairs']/26:.1f}). Across the pooled emails: {dbl['pool']} in
{dbl['pool_pairs']} (random: {dbl['pool_pairs']/26:.1f}).</li>
<li><b>Bytes.</b> Read as 5-bit numbers and regrouped into bytes, the letters give {R['five_bit_bytes']['printable']}/{R['five_bit_bytes']['total']} printable characters.
Read as one base-26 number, they give {R['base26_bytes']['printable']}/{R['base26_bytes']['total']}. Both are what random bytes give, with no hidden ASCII.</li>
</ul>
<div class="chart" id="ch-ic"><h3>Index of coincidence for 96 letters</h3>
<p class="cap">Distribution over 20,000 samples each. The marker is this email.</p></div>
<details class="tbl"><summary>Show simple extractions (none reads as anything)</summary>
<div class="scroll"><table class="t"><tr><th>Reading</th><th>Result</th></tr>{ext_rows}</table></div></details>
</section>

<section>
<h2>5. Cipher attacks, each checked against chance</h2>
<p>Each attack searches for the key that makes the output most English-like. Outputs are scored by the average log-probability of their
four-letter sequences under an English model (higher is more English-like; English stretches of this length score about
{R['english_qscore']['mean']:.1f}, random letters about {R['random_qscore']['mean']:.1f} before any key search).
Any search over many keys finds <i>something</i>, so each attack is run on the email, on random letters
(the <b>null</b>: what the same search finds in noise), and on English enciphered with a random key (the <b>control</b>: proof the attack works
on 96 letters). The “share of the way to English” column is (email − null) ÷ (control − null).</p>
<div class="scroll"><table class="t">
<tr><th>Attack</th><th>Email</th><th>Random-letter null</th><th>p (null ≥ email)</th><th>English control</th><th>Share of the way to English</th><th></th></tr>
{''.join(attack_rows)}
</table></div>
<h3>Periodic keys, periods 1–20</h3>
<p>Vigenère, Beaufort, Variant Beaufort and plaintext autokey, with every key letter hill-climbed. Each period was run on the email, on
{R['period_scan_reps']['null']} random-letter nulls and on {R['period_scan_reps']['control']} English controls. Up to period 12, the attack recovers at least
{pct(ctl_solved_12)} of the control keys. The email never comes close. Its best result is {best_name} period {best_r['p']},
{pct(best_prog)} of the way from noise to English. At that period there are only about five letters per key letter, and even the English
controls are recovered just {pct(best_r['ctl_solved'])} of the time, so the hill-climb mostly overfits. The output is
<span class="mono">{esc(best_r['plain'][:40])}…</span>.
Of the {n_tests} period tests, {low_p} {'reaches' if low_p == 1 else 'reach'} p ≤ 0.01 against the null. Among {n_tests} tests about one such value is expected by chance,
and even those sit with the noise, far below English.
Ciphertext autokey (primers 1–20) gives the same picture: the best is primer {cak_best['L']}, p = {cak_best['null_p_ge']:.2f}.</p>
<div class="multiples" id="scan"></div>
</section>

<section>
<h2>6. Tools</h2>

<div class="tool" id="t-gen">
<h3>Spam-filler generator (the “encoder”)</h3>
<p class="small muted">Makes a body and attachment name the way the spam tool appears to. Words are 5–7 letters, 3 lines, 2–8 words per line,
and letters are picked from the keyboard-order pool. With the off-by-one bug on, M and 9 can never appear.</p>
<div class="row2"><label><input type="checkbox" id="g-bug" checked> off-by-one bug (drops the last pool character)</label>
<button id="g-go">Generate</button><button id="g-many">Generate 50 and count M</button></div>
<div class="out" id="g-out"></div>
</div>

<div class="tool" id="t-fp">
<h3>Fingerprint checker</h3>
<p class="small muted">Paste a spam body to see whether it fits this generator: letters and digits counted, M and 9 checked, word lengths, IC.</p>
<textarea id="f-in" rows="3">{esc(ours['text'])}</textarea>
<div class="row2"><button id="f-go">Check</button><button id="f-ours">Use this email</button><button id="f-all">Use all ten copies</button><button id="f-en">Use an English sentence</button></div>
<div class="out" id="f-out"></div>
</div>

<div class="tool" id="t-wb">
<h3>Cipher workbench (the “decoder”)</h3>
<p class="small muted">Try any key on the email. The meter shows how English-like the output is, scored by three-letter sequences, between the
random-letter level and the English level for 96 letters. “All Caesar shifts” lists the 26 shifts by score.</p>
<textarea id="w-in" rows="3">{esc(ours['text'])}</textarea>
<div class="row2">
<select id="w-mode"><option value="vig">Vigenère (decrypt)</option><option value="beau">Beaufort</option><option value="var">Variant Beaufort</option>
<option value="pak">Plaintext autokey</option><option value="cak">Ciphertext autokey</option><option value="caesar">Caesar shift</option><option value="atbash">Atbash</option></select>
<input type="text" id="w-key" value="ELONMUSK" placeholder="key or shift">
<button id="w-go">Decrypt</button><button id="w-caesar">All Caesar shifts</button><button id="w-enc">Encrypt instead</button></div>
<div class="out" id="w-out"></div>
<div class="meterwrap"><div class="meter" id="w-meter"></div></div>
</div>

<div class="tool" id="t-b64">
<h3>Attachment decoder</h3>
<p class="small muted">Paste the attachment line or its Base64 string. The page decodes it locally and shows any link defanged as plain text. Nothing is fetched or opened.</p>
<textarea id="b-in" rows="2">{esc(dec['html'])}</textarea>
<div class="row2"><button id="b-go">Decode</button></div>
<div class="out" id="b-out"></div>
</div>
</section>

<section>
<h2>Sources and method</h2>
<ul>
<li>Post and comments: <a href="https://www.reddit.com/r/codes/comments/q39xko/random_email_i_received/">r/codes q39xko</a> by u/FlagelloFolle, read through
the Arctic Shift and PullPush Reddit archives. Sibling posts: r/codes <a href="https://www.reddit.com/r/codes/comments/q23zzm/strange_cypher_in_email/">q23zzm</a>,
<a href="https://www.reddit.com/r/codes/comments/q2m7nf/i_received_a_mysterious_email_that_may_contain_a/">q2m7nf</a>,
<a href="https://www.reddit.com/r/codes/comments/q2mbpj/i_have_received_this_through_my_email_along_with/">q2mbpj</a>,
<a href="https://www.reddit.com/r/codes/comments/q4adt7/elon_musk_files/">q4adt7</a>,
<a href="https://www.reddit.com/r/codes/comments/q6ei8l/">q6ei8l</a>,
<a href="https://www.reddit.com/r/codes/comments/q5yt1p/i_received_2_random_emails_that_were_coded_and_i/">q5yt1p</a>,
<a href="https://www.reddit.com/r/codes/comments/qbzbcb/spam_emails_with_weird_text_in_it_htmlxhtml/">qbzbcb</a>;
r/Cipher <a href="https://www.reddit.com/r/Cipher/comments/q258m7/just_received_a_strange_mass_email_that_holds/">q258m7</a>;
r/ciphers <a href="https://www.reddit.com/r/ciphers/comments/q292jb/can_someone_help_me_decode_this/">q292jb</a>;
r/Decoders <a href="https://www.reddit.com/r/Decoders/comments/q2elvp/i_got_an_email_with_this_some_htm_file_no_clue/">q2elvp</a>;
r/ARG <a href="https://www.reddit.com/r/ARG/comments/q29jcv/so_i_was_randomly_sent_this_is_it_an_arg_or_is_it/">q29jcv</a>.
u/YefimShifrin linked several of these at the time.</li>
<li>Campaign background: <a href="https://www.bleepingcomputer.com/news/security/new-elon-musk-club-crypto-giveaway-scam-promoted-via-email/">BleepingComputer, 19 Sep 2021</a>.
Technique: <a href="https://en.wikipedia.org/wiki/Hash_buster">Hash buster (Wikipedia)</a>.</li>
<li>Scripts: <span class="mono">work/samples.py</span> (every transcribed body, with its source), <span class="mono">work/analyze.py</span> (statistics, attacks, nulls and
controls; writes <span class="mono">work/results.json</span>), and <span class="mono">work/build_report.py</span> (this page). The English model is built from
<span class="mono">work/en_corpus.txt</span> (Wikipedia prose); dictionary keys come from Norvig's top-50,000 word list plus theme words (ELON, MUSK, BITCOIN, II3070, …).</li>
<li>Not done: no attachment or scam site was opened. The decoded links are quoted from the Reddit posts and decoded from the Base64 those posters gave.</li>
</ul>
</section>
</main>

<script type="application/json" id="data">{json.dumps(DATA)}</script>
<script>
(function(){{
const D = JSON.parse(document.getElementById('data').textContent);
const AL = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const NS = 'http://www.w3.org/2000/svg';
const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
function el(tag, attrs, parent){{ const e = document.createElementNS(NS, tag); for (const k in attrs) e.setAttribute(k, attrs[k]); if (parent) parent.appendChild(e); return e; }}
function h(tag, cls, parent, text){{ const e = document.createElement(tag); if (cls) e.className = cls; if (text != null) e.textContent = text; if (parent) parent.appendChild(e); return e; }}
function legend(box, items){{ const lg = h('div','legend',box); items.forEach(it => {{ const s = h('span','',lg); const i = h('i', it.kind||'', s); i.style.background = it.color; s.appendChild(document.createTextNode(it.name)); }}); }}
function tipFor(box){{ const t = h('div','tip',box); return {{
  show(ev, title, rows){{ t.replaceChildren(); h('b','',t,title); rows.forEach(r => {{ const d = h('div','row',t); const i = h('i','',d); i.style.background = r.color || 'transparent'; d.appendChild(document.createTextNode(r.text)); }});
    t.style.display = 'block'; const bb = box.getBoundingClientRect(); let x = ev.clientX - bb.left + 12, y = ev.clientY - bb.top + 12; if (x > bb.width - 190) x -= 200; t.style.left = x + 'px'; t.style.top = y + 'px'; }},
  hide(){{ t.style.display = 'none'; }} }}; }}
function table(box, head, rows){{ const d = h('details','tbl',box); h('summary','',d,'Show the data table'); const w = h('div','scroll',d); const tb = h('table','t',w);
  const tr = h('tr','',tb); head.forEach(x => h('th','',tr,x)); rows.forEach(r => {{ const tr2 = h('tr','',tb); r.forEach((x,i) => h('td', i ? 'num' : '', tr2, x)); }}); }}

// ---------------- column chart (1 or 2 series) with optional expected line
function columns(id, cats, series, opt){{
  const box = document.getElementById(id); opt = opt || {{}};
  if (series.length > 1 || opt.refName) legend(box, series.map(s => ({{name:s.name,color:s.color}})).concat(opt.refName ? [{{name:opt.refName,color:css('--ink2'),kind:'ln'}}] : []));
  const W = opt.w || 1000, H = opt.h || 260, m = {{l:44,r:10,t:12,b:28}};
  const svg = el('svg', {{viewBox:`0 0 ${{W}} ${{H}}`, width:'100%', role:'img', 'aria-label': box.querySelector('h3').textContent}}, box);
  const ymax = opt.ymax || Math.max(...series.flatMap(s => s.values), opt.ref || 0) * 1.12;
  const y = v => m.t + (H - m.t - m.b) * (1 - v / ymax);
  const ticks = opt.ticks || 4;
  for (let i = 0; i <= ticks; i++){{ const v = ymax * i / ticks; el('line', {{x1:m.l,x2:W-m.r,y1:y(v),y2:y(v),class: i ? 'grid':'axis'}}, svg); const t = el('text', {{x:m.l-6,y:y(v)+4,'text-anchor':'end'}}, svg); t.textContent = opt.fmt ? opt.fmt(v) : Math.round(v); }}
  const band = (W - m.l - m.r) / cats.length, ns = series.length, bw = Math.min(24, (band - 6) / ns);
  const tip = tipFor(box);
  cats.forEach((c, i) => {{
    const cx = m.l + band * (i + .5);
    const t = el('text', {{x:cx,y:H-10,'text-anchor':'middle'}}, svg); t.textContent = c;
    series.forEach((s, j) => {{
      const v = s.values[i], x0 = cx - ns * bw / 2 + j * bw + 1, y0 = y(v), hh = y(0) - y0;
      const r = Math.min(4, hh / 2, (bw - 2) / 2);
      const p = hh > 0.5 ? `M${{x0}},${{y(0)}} V${{y0+r}} Q${{x0}},${{y0}} ${{x0+r}},${{y0}} H${{x0+bw-2-r}} Q${{x0+bw-2}},${{y0}} ${{x0+bw-2}},${{y0+r}} V${{y(0)}} Z` : '';
      if (p) el('path', {{d:p, fill:s.color, class:'mk'}}, svg);
      if (opt.zeroLabel && v === 0){{ const z = el('text', {{x:cx,y:y(0)-6,'text-anchor':'middle','font-weight':'700'}}, svg); z.textContent = '0'; z.style.fill = css('--ink'); }}
    }});
    const hit = el('rect', {{x:cx-band/2,y:m.t,width:band,height:H-m.t-m.b,class:'hit',tabindex:0}}, svg);
    const show = ev => tip.show(ev, (opt.catName||'') + c, series.map(s => ({{color:s.color,text:`${{opt.fmt ? opt.fmt(s.values[i]) : s.values[i]}}  ${{s.name}}`}})).concat(opt.ref != null ? [{{color:css('--ink2'),text:`${{opt.fmt ? opt.fmt(opt.ref) : opt.ref.toFixed(1)}}  ${{opt.refName}}`}}] : []));
    hit.addEventListener('pointermove', show); hit.addEventListener('pointerleave', () => tip.hide());
    hit.addEventListener('focus', ev => {{ const b = hit.getBoundingClientRect(); show({{clientX:b.left+b.width/2, clientY:b.top+20}}); }}); hit.addEventListener('blur', () => tip.hide());
  }});
  if (opt.ref != null){{ el('line', {{x1:m.l,x2:W-m.r,y1:y(opt.ref),y2:y(opt.ref),stroke:css('--ink2'),'stroke-width':2}}, svg); }}
  table(box, ['', ...series.map(s => s.name)].concat(opt.ref != null ? [opt.refName] : []), cats.map((c,i) => [c, ...series.map(s => opt.fmt ? opt.fmt(s.values[i]) : String(s.values[i]))].concat(opt.ref != null ? [opt.fmt ? opt.fmt(opt.ref) : opt.ref.toFixed(1)] : [])));
}}

// ---------------- line chart with crosshair (x numeric)
function lines(box, xs, series, opt){{
  opt = opt || {{}};
  legend(box, series.map(s => ({{name:s.name,color:s.color,kind:s.band ? 'band' : 'ln'}})).concat(opt.marker ? [{{name:opt.marker.name,color:css('--ink'),kind:'ln'}}] : []));
  const W = opt.w || 1000, H = opt.h || 260, m = {{l:48,r:12,t:12,b:30}};
  const svg = el('svg', {{viewBox:`0 0 ${{W}} ${{H}}`, width:'100%', role:'img', 'aria-label': opt.label || ''}}, box);
  const [y0, y1] = opt.yr, [x0, x1] = [xs[0], xs[xs.length-1]];
  const X = v => m.l + (W - m.l - m.r) * (v - x0) / (x1 - x0), Y = v => m.t + (H - m.t - m.b) * (1 - (v - y0) / (y1 - y0));
  (opt.yticks).forEach((v,i) => {{ el('line', {{x1:m.l,x2:W-m.r,y1:Y(v),y2:Y(v),class: i ? 'grid':'axis'}}, svg); const t = el('text', {{x:m.l-6,y:Y(v)+4,'text-anchor':'end'}}, svg); t.textContent = opt.yfmt ? opt.yfmt(v) : v; }});
  (opt.xticks).forEach(v => {{ const t = el('text', {{x:X(v),y:H-10,'text-anchor':'middle'}}, svg); t.textContent = opt.xfmt ? opt.xfmt(v) : v; }});
  if (opt.xlabel){{ const t = el('text', {{x:W-m.r,y:H-10,'text-anchor':'end'}}, svg); t.textContent = opt.xlabel; }}
  series.forEach(s => {{
    if (s.band){{ const up = xs.map((x,i) => `${{X(x)}},${{Y(s.hi[i])}}`), dn = xs.map((x,i) => `${{X(x)}},${{Y(s.lo[i])}}`).reverse();
      el('polygon', {{points: up.concat(dn).join(' '), fill:s.color, opacity:.12}}, svg); }}
    if (s.values){{ el('polyline', {{points: xs.map((x,i) => `${{X(x)}},${{Y(s.values[i])}}`).join(' '), fill:'none', stroke:s.color, 'stroke-width':2, 'stroke-linejoin':'round','stroke-linecap':'round'}}, svg);
      if (s.dots) xs.forEach((x,i) => el('circle', {{cx:X(x),cy:Y(s.values[i]),r:4,fill:s.color,stroke:css('--panel'),'stroke-width':2}}, svg)); }}
  }});
  if (opt.marker){{ const mx = X(opt.marker.x); el('line', {{x1:mx,x2:mx,y1:m.t,y2:H-m.b,stroke:css('--ink'),'stroke-width':2}}, svg);
    const t = el('text', {{x:mx+6,y:m.t+12}}, svg); t.textContent = opt.marker.label; t.style.fill = css('--ink'); }}
  const cross = el('line', {{x1:0,x2:0,y1:m.t,y2:H-m.b,stroke:css('--axis'),'stroke-width':1,visibility:'hidden'}}, svg);
  const tip = tipFor(box);
  const hit = el('rect', {{x:m.l,y:m.t,width:W-m.l-m.r,height:H-m.t-m.b,class:'hit',tabindex:0}}, svg);
  function at(ev){{ const b = svg.getBoundingClientRect(); const vx = (ev.clientX - b.left) / b.width * W; let i = 0, best = 1e9;
    xs.forEach((x,k) => {{ const d = Math.abs(X(x) - vx); if (d < best){{ best = d; i = k; }} }});
    cross.setAttribute('x1', X(xs[i])); cross.setAttribute('x2', X(xs[i])); cross.setAttribute('visibility','visible');
    tip.show(ev, (opt.xname || '') + (opt.xfmt ? opt.xfmt(xs[i]) : xs[i]), series.map(s => ({{color:s.color, text: s.tipText ? s.tipText(i) : `${{(opt.yfmt||String)(s.values[i])}}  ${{s.name}}`}}))); }}
  hit.addEventListener('pointermove', at); hit.addEventListener('pointerleave', () => {{ tip.hide(); cross.setAttribute('visibility','hidden'); }});
  hit.addEventListener('focus', () => {{ const b = svg.getBoundingClientRect(); at({{clientX:b.left + b.width/2, clientY:b.top + 30}}); }});
  hit.addEventListener('blur', () => {{ tip.hide(); cross.setAttribute('visibility','hidden'); }});
}}

const C = D.charts;
const pctf = v => (100*v).toFixed(0) + '%';
columns('ch-wordlen', C.wordlen.cats, [{{name:'Spam bodies (pooled)', values:C.wordlen.spam, color:css('--s1')}}, {{name:'English prose', values:C.wordlen.english, color:css('--s2')}}], {{fmt:pctf, ymax:0.4, ticks:4, catName:'Length '}});
columns('ch-letters', C.letters.cats, [{{name:'Letters seen', values:C.letters.counts, color:css('--s1')}}], {{ref:C.letters.expected, refName:'expected if uniform', zeroLabel:true, w:560, h:300, catName:'Letter '}});
columns('ch-digits', C.digits.cats, [{{name:'Digits seen', values:C.digits.counts, color:css('--s1')}}], {{ref:C.digits.expected, refName:'expected if uniform', zeroLabel:true, w:560, h:300, catName:'Digit '}});

(function(){{ const box = document.getElementById('ch-ic');
  lines(box, C.ic.x, [{{name:'Random letters', values:C.ic.rand, color:css('--s1')}}, {{name:'English text', values:C.ic.en, color:css('--s2')}}],
    {{yr:[0, Math.max(...C.ic.rand, ...C.ic.en)*1.1], yticks:[0,0.1,0.2,0.3], yfmt:v => (100*v).toFixed(0)+'%', xticks:[0.02,0.03,0.04,0.05,0.06,0.07,0.08,0.09,0.10], xfmt:v => v.toFixed(3),
      xname:'IC ≈ ', marker:{{x:C.ic.ours, label:'this email ' + C.ic.ours.toFixed(4), name:'this email'}}, label:'IC distributions'}});
  table(box, ['IC bin centre','Random letters','English text'], C.ic.x.map((x,i) => [x.toFixed(3), pctf(C.ic.rand[i]), pctf(C.ic.en[i])]));
}})();

(function(){{ const wrap = document.getElementById('scan');
  Object.values(C.scan).forEach(v => {{
    const box = h('div','chart',wrap); h('h3','',box, v.name); h('p','cap',box,'Best score found at each period (higher = more English-like).');
    const xs = v.rows.map(r => r.p);
    lines(box, xs, [
      {{name:'Random-letter null (mean ± 2 sd)', values:v.rows.map(r => r.nm), lo:v.rows.map(r => r.nm - 2*r.nsd), hi:v.rows.map(r => r.nm + 2*r.nsd), band:true, color:css('--s2'),
        tipText:i => `${{v.rows[i].nm.toFixed(2)}} ± ${{(2*v.rows[i].nsd).toFixed(2)}}  random null`}},
      {{name:'English control (mean)', values:v.rows.map(r => r.ctl), color:css('--s3'), tipText:i => `${{v.rows[i].ctl.toFixed(2)}}  English control (${{pctf(v.rows[i].solved)}} keys found)`}},
      {{name:'This email', values:v.rows.map(r => r.ours), color:css('--s1'), dots:true, tipText:i => `${{v.rows[i].ours.toFixed(2)}}  this email (p = ${{v.rows[i].pv.toFixed(2)}})`}},
    ], {{w:620, h:250, yr:[-7.5,-3.5], yticks:[-7.5,-6.5,-5.5,-4.5,-3.5], xticks:[1,5,10,15,20], xname:'Period ', label:v.name + ' period scan'}});
    table(box, ['Period','Email','Null mean','Null sd','p','Control','Control keys found','Best key (email)'], v.rows.map(r => [String(r.p), r.ours.toFixed(2), r.nm.toFixed(2), r.nsd.toFixed(2), r.pv.toFixed(2), r.ctl.toFixed(2), pctf(r.solved), r.key]));
  }});
}})();

// ---------------- tools
const clean = s => s.toUpperCase().replace(/[^A-Z]/g, '');
const tri = (() => {{ const b = atob(D.tri.b64), a = new Float32Array(b.length); for (let i = 0; i < b.length; i++) a[i] = D.tri.lo + b.charCodeAt(i) / 255 * (D.tri.hi - D.tri.lo); return a; }})();
function tscore(s){{ s = clean(s); if (s.length < 3) return null; let t = 0; for (let i = 0; i + 2 < s.length; i++) t += tri[(s.charCodeAt(i)-65)*676 + (s.charCodeAt(i+1)-65)*26 + (s.charCodeAt(i+2)-65)]; return t / (s.length - 2); }}

// generator
const POOL_L = 'QWERTYUIOPASDFGHJKLZXCVBNM', POOL_D = '0123456789';
function pick(pool, bug){{ return pool[Math.floor(Math.random() * (bug ? pool.length - 1 : pool.length))]; }}
function ri(a, b){{ return a + Math.floor(Math.random() * (b - a + 1)); }}
function genBody(bug){{ const L = []; for (let l = 0; l < 3; l++){{ const W = []; const nw = ri(2, 8); for (let w = 0; w < nw; w++){{ let s = ''; const n = ri(5, 7); for (let k = 0; k < n; k++) s += pick(POOL_L, bug); W.push(s); }} L.push(W.join(' ')); }} return L.join('\\n'); }}
function genName(bug){{ const v = ['Open','Sign Up','Register','Info','Project','Page','Club'][ri(0,6)]; let c = pick(POOL_L,bug) + pick(POOL_L,bug); const nd = ri(3,5); for (let k = 0; k < nd; k++) c += pick(POOL_D,bug); return `Elon Musk ${{v}} ${{c}} .htm`; }}
const gOut = document.getElementById('g-out'), gBug = document.getElementById('g-bug');
document.getElementById('g-go').onclick = () => {{ gOut.textContent = genBody(gBug.checked) + '\\n\\nAttachment: ' + genName(gBug.checked); }};
document.getElementById('g-many').onclick = () => {{ let L = 0, M = 0, Dg = 0, N9 = 0; for (let i = 0; i < 50; i++){{ const b = genBody(gBug.checked) + genName(gBug.checked); for (const ch of b){{ if (ch >= 'A' && ch <= 'Z'){{ L++; if (ch === 'M') M++; }} else if (ch >= '0' && ch <= '9'){{ Dg++; if (ch === '9') N9++; }} }} }}
  gOut.textContent = `50 emails: ${{L}} letters, ${{M}} of them M (uniform would give about ${{(L/26).toFixed(0)}}); ${{Dg}} digits, ${{N9}} of them 9.` + (gBug.checked ? '\\nWith the bug on, M and 9 never appear, just as in every real copy.' : '\\nWith the bug off, M and 9 appear at their normal rate.'); }};
document.getElementById('g-go').click();

// fingerprint checker
const fIn = document.getElementById('f-in'), fOut = document.getElementById('f-out');
const ALLTEN = {json.dumps([s['text'] for s in SAMPLES if s['pool']])};
function fp(){{ const t = fIn.value.toUpperCase(); let L = 0, M = 0, Dg = 0, N9 = 0; const cnt = {{}};
  for (const ch of t){{ if (ch >= 'A' && ch <= 'Z'){{ L++; cnt[ch] = (cnt[ch]||0) + 1; if (ch === 'M') M++; }} else if (ch >= '0' && ch <= '9'){{ Dg++; if (ch === '9') N9++; }} }}
  const words = t.split(/\\s+/).filter(w => /[A-Z]/.test(w)); const lens = words.map(w => w.replace(/[^A-Z]/g,'').length);
  const in57 = lens.filter(n => n >= 5 && n <= 7).length;
  let ic = 0; for (const k in cnt) ic += cnt[k] * (cnt[k] - 1); ic = L > 1 ? ic / (L * (L - 1)) : 0;
  const lr = M === 0 ? Math.pow(26/25, L) * (N9 === 0 ? Math.pow(10/9, Dg) : 0) : 0;
  const lines = [`${{L}} letters, M: ${{M}}   ·   ${{Dg}} digits, 9: ${{N9}}`, `words with 5–7 letters: ${{in57}} of ${{words.length}}   ·   IC ${{ic.toFixed(4)}} (random ≈ 0.038–0.040, English ≈ 0.066–0.072)`];
  if (M > 0 || N9 > 0) lines.push('Contains M or 9, so this text was not made by this generator, which never writes either.');
  else lines.push(`No M and no 9: the generator is ${{lr >= 1000 ? lr.toExponential(1) : lr.toFixed(1)}} times more likely than uniform random letters to produce this.`);
  fOut.textContent = lines.join('\\n'); }}
document.getElementById('f-go').onclick = fp;
document.getElementById('f-ours').onclick = () => {{ fIn.value = D.ours; fp(); }};
document.getElementById('f-all').onclick = () => {{ fIn.value = ALLTEN.join('\\n\\n'); fp(); }};
document.getElementById('f-en').onclick = () => {{ fIn.value = 'MY MOTHER MADE ME MEMORIZE NINETY NINE NUMBERS'; fp(); }};
fp();

// workbench
const wIn = document.getElementById('w-in'), wOut = document.getElementById('w-out'), wKey = document.getElementById('w-key'), wMode = document.getElementById('w-mode'), wMeter = document.getElementById('w-meter');
function keyArr(k){{ const c = clean(k); if (c.length) return [...c].map(ch => ch.charCodeAt(0) - 65); const n = parseInt(k, 10); return isNaN(n) ? [0] : [((n % 26) + 26) % 26]; }}
function run(text, mode, key, enc){{
  const out = []; const K = keyArr(key); let ki = 0; const prevP = [], prevC = [];
  for (const ch of text.toUpperCase()){{
    if (ch < 'A' || ch > 'Z'){{ out.push(ch); continue; }}
    const c = ch.charCodeAt(0) - 65; let p;
    const i = ki++, k = K[i % K.length];
    if (mode === 'atbash') p = 25 - c;
    else if (mode === 'caesar') p = enc ? (c + K[0]) % 26 : (c - K[0] + 26) % 26;
    else if (mode === 'vig') p = enc ? (c + k) % 26 : (c - k + 26) % 26;
    else if (mode === 'beau') p = (k - c + 26) % 26;
    else if (mode === 'var') p = enc ? (c - k + 26) % 26 : (c + k) % 26;
    else if (mode === 'pak'){{ const kk = i < K.length ? K[i] : (enc ? prevP[i - K.length] : prevP[i - K.length]);
      if (enc){{ p = (c + kk) % 26; prevP.push(c); }} else {{ p = (c - kk + 26) % 26; prevP.push(p); }} }}
    else if (mode === 'cak'){{ const kk = i < K.length ? K[i] : prevC[i - K.length];
      if (enc){{ p = (c + kk) % 26; prevC.push(p); }} else {{ p = (c - kk + 26) % 26; prevC.push(c); }} }}
    out.push(AL[p]);
  }}
  return out.join('');
}}
function meter(sc){{ wMeter.replaceChildren(); const lo = D.tri.rand5 - 0.6, hi = D.tri.en95 + 0.2; const X = v => Math.max(0, Math.min(100, (v - lo) / (hi - lo) * 100));
  [['bandr',D.tri.rand5,D.tri.rand95],['bande',D.tri.en5,D.tri.en95]].forEach(([c,a,b]) => {{ const d = h('div',c,wMeter); d.style.left = X(a) + '%'; d.style.width = (X(b) - X(a)) + '%'; }});
  [[D.tri.rand,'random letters (5–95%)'],[D.tri.en,'English (5–95%)']].forEach(([v,l]) => {{ const d = h('div','lab',wMeter,l); d.style.left = X(v) + '%'; }});
  if (sc != null){{ const p = h('div','pin',wMeter); p.style.left = `calc(${{X(sc)}}% - 1px)`; p.title = 'score ' + sc.toFixed(2); }} }}
function wb(enc){{ const o = run(wIn.value, wMode.value, wKey.value, enc); const sc = tscore(o);
  wOut.textContent = o + (sc != null ? `\\n\\nscore ${{sc.toFixed(2)}}   (random letters ${{D.tri.rand5.toFixed(2)}} to ${{D.tri.rand95.toFixed(2)}}, English ${{D.tri.en5.toFixed(2)}} to ${{D.tri.en95.toFixed(2)}})` : ''); meter(sc); }}
document.getElementById('w-go').onclick = () => wb(false);
document.getElementById('w-enc').onclick = () => wb(true);
document.getElementById('w-caesar').onclick = () => {{ const rows = []; for (let s = 0; s < 26; s++){{ const o = run(wIn.value, 'caesar', String(s), false); rows.push([tscore(o), s, clean(o)]); }}
  rows.sort((a,b) => b[0] - a[0]); wOut.textContent = rows.map(r => `shift ${{String(r[1]).padStart(2)}}  ${{r[0].toFixed(2)}}  ${{r[2].slice(0,60)}}`).join('\\n'); meter(rows[0][0]); }};
wb(false);

// attachment decoder
const bIn = document.getElementById('b-in'), bOut = document.getElementById('b-out');
const defang = s => s.replace(/https?:\\/\\//gi, m => m.toLowerCase().replace('http','hxxp')).replace(/\\./g, '[.]');
document.getElementById('b-go').onclick = () => {{ let v = bIn.value.trim(); const m = v.match(/atob\\(\\s*['"]([^'"]+)['"]\\s*\\)/); if (m) v = m[1];
  try {{ const d = atob(v.replace(/\\s+/g,'')); bOut.textContent = 'Base64: ' + v + '\\nDecoded (defanged, not a link): ' + defang(d.trim()); }}
  catch (e) {{ bOut.textContent = 'Not valid Base64.'; }} }};
document.getElementById('b-go').click();
}})();
</script>
</body>
</html>
"""
open(os.path.join(HERE, "..", "index.html"), "w").write(page)
print("wrote index.html", len(page), "bytes; trigram refs en", round(TRI["en"], 3), "rand", round(TRI["rand"], 3))
