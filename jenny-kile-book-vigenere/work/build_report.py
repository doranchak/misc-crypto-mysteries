# Builds ../index.html from the verified solution and the saved results.
# usage: python3 -I build_report.py   (run from work/)
import json, html

CT = "sisewep fkpa mgka zyx tigshy sx e dixa alv ezze swtskkmnjgc"
PT = "realize life ends one minute at a time and live accordingly"
KEY_PHRASE = "Best of luck with all that you seek. Always treasure the adventure."
A = 'abcdefghijklmnopqrstuvwxyz'
ct = CT.replace(' ', ''); pt = PT.replace(' ', '')
kp = ''.join(ch for ch in KEY_PHRASE.lower() if ch.isalpha())[:len(ct)]
kd = ''.join(A[(A.index(c) - A.index(p)) % 26] for c, p in zip(ct, pt))      # key implied by the answer
assert len(ct) == len(pt) == 49
diff = [i for i in range(49) if kd[i] != kp[i]]
assert diff == [14], diff

ana = json.load(open('../results/analyze.json'))
b0 = json.load(open('../results/beam_B5000_beta1.0_gamma0.0.json'))
b3 = json.load(open('../results/beam_B5000_beta1.0_gamma0.3.json'))
nulls = [float(l.split()[-1]) for l in open('../results/null_beam.txt') if l.strip()]

POST = "https://www.reddit.com/r/ciphers/comments/1ylnhbs/vigenere_cipher/"
def cl(cid): return POST + cid + "/"

# ---------- per-word key table ----------
rows = []
pos = 0
for wi, (cw, pw) in enumerate(zip(CT.split(), PT.split())):
    n = len(cw)
    ks = kd[pos:pos + n]; sh = ' '.join(str(A.index(k)) for k in ks)
    kcell = ''.join(f'<b class="bad" title="the key phrase has {kp[pos+j].upper()} here">{k.upper()}</b>' if pos + j in diff else k.upper() for j, k in enumerate(ks))
    rows.append(f'<tr><td>{wi+1}</td><td class="mono">{pos+1}&ndash;{pos+n}</td><td class="mono">{cw}</td>'
                f'<td class="mono">{kcell}</td><td class="mono small">{sh}</td><td class="mono"><b>{pw}</b></td></tr>')
    pos += n
word_table = '\n'.join(rows)

# letter maps
c2p, p2c = {}, {}
for i, (c, p) in enumerate(zip(ct, pt)):
    c2p.setdefault(c, []).append((p, i + 1)); p2c.setdefault(p, []).append((c, i + 1))
def fmt(lst):
    out = {}
    for x, i in lst: out.setdefault(x, []).append(i)
    return ', '.join(f'<b>{x}</b>&nbsp;<span class="small">({" ".join(map(str, ii))})</span>' for x, ii in sorted(out.items()))
c2p_rows = '\n'.join(f'<tr><td class="mono"><b>{c}</b></td><td>{len(c2p[c])}</td><td class="mono">{fmt(c2p[c])}</td></tr>' for c in A if c in c2p)
p2c_rows = '\n'.join(f'<tr><td class="mono"><b>{p}</b></td><td>{len(p2c[p])}</td><td class="mono">{fmt(p2c[p])}</td></tr>' for p in A if p in p2c)
absent_c = ' '.join(c for c in A if c not in c2p)
absent_p = ' '.join(p for p in A if p not in p2c)

per_rows = '\n'.join(
    f'<tr{" class=hit" if r["period"] in () else ""}><td>{r["period"]}</td><td class="mono">{r["real"]:.2f}</td>'
    f'<td class="mono">{r["null"]:.2f}</td></tr>' for r in ana['periodic'])

slot_words = CT.split()
beam_rows = '\n'.join(
    f'<tr><td>{e["slot"]+1}</td><td class="mono">{slot_words[e["slot"]]}</td><td class="mono">{e["true_rank"]+1 if e["true_rank"] is not None else "lost"}</td>'
    f'<td class="mono">{(e3["true_rank"]+1) if e3["true_rank"] is not None else "lost"}</td></tr>'
    for e, e3 in zip(b0['log'], b3['log']))

DATA = json.dumps({'ct': CT, 'pt': PT, 'kd': kd, 'kp': kp, 'diff': diff, 'keyPhrase': KEY_PHRASE})

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Vigen&egrave;re cipher from Jenny Kile's Introduction to Codes and Ciphers &mdash; solved</title>
<style>
  :root {{
    --bg:#fafaf8; --fg:#1d1d1b; --muted:#6b6b66; --line:#dcdcd4; --card:#fff;
    --accent:#0b6e4f; --accent-bg:#e3f3ec; --warn:#a4400f; --warn-bg:#fbeadf;
    --c0:#d6e4ff; --c1:#ffe3c4; --sp:#6a2c4a;
    --mono: ui-monospace,"SF Mono",Menlo,Consolas,monospace;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg:#17181a; --fg:#e8e8e3; --muted:#9a9a92; --line:#333537; --card:#1f2022;
      --accent:#5fd1a2; --accent-bg:#173326; --warn:#f0a070; --warn-bg:#3a2416;
      --c0:#24385e; --c1:#5a3b17; --sp:#9a5a7a; }}
  }}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
  main{{max-width:980px;margin:0 auto;padding:32px 20px 80px}}
  h1{{font-size:1.6rem;margin:0 0 4px}}
  h2{{font-size:1.15rem;margin:40px 0 8px;padding-top:8px;border-top:1px solid var(--line)}}
  h3{{font-size:1rem;margin:22px 0 6px}}
  p{{margin:8px 0}} .sub{{color:var(--muted);margin-bottom:14px}}
  code,.mono{{font-family:var(--mono);font-size:.9em}}
  .small{{font-size:.8rem;color:var(--muted)}}
  .card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}}
  .answer{{background:var(--accent-bg);border-color:var(--accent)}}
  .answer .pt{{font-size:1.25rem;font-weight:600;margin-top:4px;font-family:var(--mono)}}
  .label{{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}}
  .ctline{{font-family:var(--mono);font-size:1.35rem;letter-spacing:.02em;word-spacing:.25em}}
  .note{{background:var(--warn-bg);border:1px solid var(--warn);border-radius:8px;padding:10px 14px;font-size:.92rem;margin:12px 0}}
  table{{border-collapse:collapse;width:100%;font-size:.88rem;margin:6px 0}}
  th,td{{border-bottom:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:top}}
  th{{color:var(--muted);font-weight:600}}
  tr.hit td{{background:var(--accent-bg);font-weight:600}}
  .ok{{color:var(--accent);font-weight:600}} .bad{{color:var(--warn);font-weight:700}}
  a{{color:var(--accent)}}
  ul,ol{{margin:6px 0 6px 20px;padding:0}}
  blockquote{{margin:8px 0;padding:6px 12px;border-left:3px solid var(--line);background:var(--card)}}
  .toc li{{margin:2px 0}}
  details.spoiler{{margin:.7em 0}}
  details.spoiler > summary{{display:inline-block;cursor:pointer;list-style:none;background:var(--sp);color:#fff;padding:.35em .95em;border-radius:5px;font-size:.9em;user-select:none}}
  details.spoiler > summary::-webkit-details-marker{{display:none}}
  details.spoiler > summary::before{{content:"Show spoiler: "}}
  details.spoiler[open] > summary::before{{content:"Hide spoiler: "}}
  details.spoiler[open] > summary{{opacity:.8}}
  details.spoiler > .sp-body{{border-left:4px solid var(--sp);padding:.1em 0 .1em 1em;margin-top:.6em}}
  /* alignment strip */
  .strip{{display:flex;flex-wrap:wrap;gap:3px;margin:10px 0;font-family:var(--mono)}}
  .col{{display:flex;flex-direction:column;align-items:center;min-width:28px;border:1px solid var(--line);border-radius:6px;padding:3px 2px;cursor:pointer;background:var(--card)}}
  .col span{{display:block;height:21px;line-height:21px;font-size:.95rem}}
  .col span.s{{height:15px;line-height:15px}}
  .col.lab{{border:none;background:none;cursor:default;align-items:flex-end;padding-right:6px}}
  .col.lab span{{font-size:.68rem;color:var(--muted);font-family:system-ui,sans-serif;font-weight:400}}
  .col .c{{font-weight:700}} .col .k{{color:#2f5fb3}} .col .s{{font-size:.68rem;color:var(--muted)}} .col .p{{color:var(--accent);font-weight:700}}
  .col.gap{{border-style:dashed;cursor:default;opacity:.6;min-width:10px}}
  .col.err{{background:var(--warn-bg);border-color:var(--warn)}}
  .col.cur{{outline:3px solid var(--accent);outline-offset:1px}}
  @media (prefers-color-scheme: dark){{.col .k{{color:#8fb4ff}}}}
  .tabwrap{{overflow-x:auto}}
  table.tab{{border-collapse:collapse;width:auto;font-family:var(--mono);font-size:.72rem;margin:6px 0}}
  table.tab td,table.tab th{{border:1px solid var(--line);width:21px;height:19px;padding:0;text-align:center;color:var(--muted)}}
  table.tab th{{background:var(--card);color:var(--fg)}}
  table.tab td.r{{background:var(--c0);color:var(--fg)}}
  table.tab td.cc{{background:var(--c1);color:var(--fg)}}
  table.tab td.x{{background:var(--accent);color:#fff;font-weight:700}}
  table.tab th.x{{background:var(--accent);color:#fff}}
  .explain{{font-family:var(--mono);font-size:.92rem;margin:6px 0;min-height:1.5em}}
  label.field{{display:block;margin:10px 0 2px;font-size:.85rem;color:var(--muted)}}
  input[type=text],textarea,select{{font-family:var(--mono);font-size:.9rem;padding:7px 9px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg)}}
  textarea,input.wide{{width:100%}}
  .row{{display:flex;gap:8px;flex-wrap:wrap;margin:8px 0;align-items:center}}
  button{{font:inherit;font-size:.85rem;padding:6px 12px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:6px;cursor:pointer}}
  button:hover{{border-color:var(--accent)}}
  .out{{font-family:var(--mono);padding:10px 12px;background:var(--bg);border:1px dashed var(--line);border-radius:6px;white-space:pre-wrap;word-break:break-word;min-height:2.6em}}
  .out mark{{background:var(--warn-bg);color:var(--warn);font-weight:700}}
  .src{{font-family:var(--mono);font-size:.82rem;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;white-space:pre-wrap;word-break:break-word}}
</style>
</head>
<body>
<main>
<h1>&ldquo;vigenere cipher&rdquo; from Jenny Kile's <i>Introduction to Codes and Ciphers</i> &mdash; solved</h1>
<p class="sub">u/Wild_Wonder533 copied a 49-letter Vigen&egrave;re cipher from Jenny Kile's book <i>Introduction to Codes and Ciphers</i> (2019) and asked r/ciphers for help. The book gives neither the key nor the answer, and the online Vigen&egrave;re solvers the poster tried came back with nothing. Two Reddit users solved it within four hours. <b>u/AreARedCarrot</b> posted the plaintext and <b>u/Ok_Confusion7540</b> posted the key. I re-derived both from the ciphertext. They match on 48 of the 49 letters. The one that doesn't match is a slip in the ciphertext as posted, or in the key letter used at that spot.</p>

<div class="card">
  <div class="label">The ciphertext (post text, lower case as posted)</div>
  <div class="ctline">sisewep fkpa mgka zyx tigshy sx e dixa alv ezze swtskkmnjgc</div>
  <p class="small" style="margin:6px 0 0">11 words, 49 letters. Source: <a href="{POST}">r/ciphers post 1ylnhbs</a>, 2026-12-15.</p>
</div>

<div class="note"><b>Why the spoiler buttons.</b> The last pages of this book hold a set of &ldquo;New Forrest Fenn Coded Words&rdquo;. The author's site promises a Forrest Fenn Gold Medallion to the first person who solves them and sends a claim (<a href="https://mysteriouswritings.com/new-forrest-fenn-coded-words-in-the-book-introduction-to-codes-and-ciphers-and-the-solution-to-the-coded-words-in-armchair-treasure-hunts/">MW post, June 2019</a>). I could not see the book. So I could not confirm whether this cipher is that challenge, or whether the medallion was ever claimed. The answer, the key, and every step that gives them away are behind <b>Show spoiler</b> buttons. Note that the Reddit thread already shows the answer, also behind a spoiler tag. The source, the transcription and the open questions are spoiler-free.</div>

<details class="spoiler"><summary>the answer and the key</summary><div class="sp-body">
<div class="card answer">
  <div class="label">Plaintext (u/AreARedCarrot)</div>
  <div class="pt">realize life ends one minute at a time and live accordingly</div>
  <div class="label" style="margin-top:12px">Key (u/Ok_Confusion7540): a running key, not a repeating keyword</div>
  <div class="pt" style="font-size:1.05rem">Best of luck with all that you seek. Always treasure the adve<span class="small">nture</span></div>
  <p style="margin:8px 0 0">This is a standard Vigen&egrave;re (cipher = plain + key, mod 26). The key moves on letters only, and the spaces are kept. The key is the first 49 letters of the sentence <i>&ldquo;Best of luck with all that you seek. Always treasure the adventure.&rdquo;</i> It never repeats, which is why tools that hunt for a short repeating keyword find nothing. &ldquo;Always Treasure the Adventure!&rdquo; is Jenny Kile's sign-off on her Mysterious Writings site.</p>
  <p style="margin:6px 0 0"><b class="bad">One letter is off.</b> The 15th letter (the <code>a</code> of <code>mgka</code>) only gives <i>ends</i> if that key letter is <b>I</b> (&ldquo;with <u>i</u>ll&rdquo;). With the phrase's <b>A</b> (&ldquo;with <u>a</u>ll&rdquo;), it decrypts to <i>end<u>a</u></i>. The correct ciphertext letter would be <code>s</code>, and <code>s</code> and <code>a</code> are neighbours on a QWERTY keyboard (<a href="#error">details</a>).</p>
</div>
</div></details>

<h2>Contents</h2>
<ul class="toc">
  <li><a href="#source">Source and citations</a> (comment texts behind a spoiler)</li>
  <li><a href="#transcription">Transcription</a></li>
  <li><a href="#why">Why the online solvers came back with nothing</a> <span class="small">(spoiler: hint)</span></li>
  <li><a href="#check">How the posted answer was checked</a> <span class="small">(spoiler)</span></li>
  <li><a href="#error">The one wrong letter</a> <span class="small">(spoiler)</span></li>
  <li><a href="#attack">Solving it without being told the key</a> <span class="small">(spoiler)</span></li>
  <li><a href="#keytable">Full key table</a> <span class="small">(spoiler)</span></li>
  <li><a href="#viz">Visualizer</a> <span class="small">(spoiler)</span></li>
  <li><a href="#tool">Encoder / decoder</a> <span class="small">(spoiler)</span></li>
  <li><a href="#negative">What was ruled out</a> <span class="small">(spoiler: hints)</span></li>
  <li><a href="#open">Open questions</a></li>
  <li><a href="#files">Files</a></li>
</ul>

<h2 id="source">Source and citations</h2>
<ul>
  <li><b>Post:</b> <a href="{POST}">&ldquo;vigenere cipher&rdquo;</a> on r/ciphers by <a href="https://www.reddit.com/user/Wild_Wonder533/">u/Wild_Wonder533</a>, 2026-12-15 18:27 UTC, flair &ldquo;Unsolved&rdquo;. The poster crossposted it to r/Decoders as <a href="https://www.reddit.com/r/Decoders/comments/1ylnhxw/vigenere_cipher/">1ylnhxw</a>. The crosspost is a bare link with no comments in the archive.</li>
  <li><b>Comments used</b> (all 2026-12-15):
    <ul>
      <li><a href="{cl('19u6cyvxcts3m')}">u/AreARedCarrot, 20:31 UTC</a> asked which book. <a href="{cl('19u6dg5azrix1')}">u/Wild_Wonder533, 20:42 UTC</a>: &ldquo;Introduction to codes and ciphers by Jenny Kile&rdquo;.</li>
      <li><a href="{cl('19u6ghglep11h')}">u/AreARedCarrot, 21:50 UTC</a> posted the plaintext (spoiler-tagged).</li>
      <li><a href="{cl('19u6idqropdac')}">u/Ok_Confusion7540, 22:32 UTC</a> posted the key and noted that the ciphertext &ldquo;has an error in it at some point&rdquo;. In <a href="{cl('19u6ij222rywz')}">a reply at 22:36 UTC</a>, they withdrew their guess that it came from Forrest Fenn.</li>
    </ul>
  </li>
</ul>
<details class="spoiler"><summary>the comment texts, verbatim</summary><div class="sp-body">
<blockquote><b>u/AreARedCarrot:</b> This looks difficult or probably needs some name, sentence, or context from the book. What's the name of the book?</blockquote>
<blockquote><b>u/Wild_Wonder533:</b> Introduction to codes and ciphers by Jenny Kile</blockquote>
<blockquote><b>u/AreARedCarrot:</b> Solution: &gt;!realize life ends one minute at a time and live accordingly!&lt;</blockquote>
<blockquote><b>u/Ok_Confusion7540:</b> Best of luck with all that you seek. Always treasure the adventure. Though it has an error in it at some point. It&rsquo;s from forest fenn not an original cipher of the book (though took me till after deciphering to see that). It uses a running key not a keyword so personally I think it&rsquo;s harder but there&rsquo;s the answer.</blockquote>
<blockquote><b>u/Ok_Confusion7540:</b> Sorry I&rsquo;m wrong it&rsquo;s not forest fenn just sounds really close to something I heard when that whole adventure stuff was happening. It probably is from the boo then since OP has read it as I haven&rsquo;t</blockquote>
<p class="small">The AutoModerator welcome comment is not quoted. Nobody in the thread wrote &ldquo;Solved!&rdquo; and the poster did not reply to either solution before the archive copy was made.</p>
</div></details>
<ul>
  <li><b>Fetched with</b> the Arctic Shift Reddit archive: <code>https://arctic-shift.photon-reddit.com/api/posts/ids?ids=1ylnhbs</code>, <code>.../api/comments/search?link_id=1ylnhbs</code>, and the same for 1ylnhxw and for the poster's other posts and comments (<code>src/*.json</code>).</li>
  <li><b>The book:</b> Jenny Kile, <i>Introduction to Codes and Ciphers: Plus 20 Famous Unsolved Codes, Ciphers, and Mysterious Writings. Can You Solve Them?</i> (Mysterious Writings, May 2019, 176&nbsp;pp., ISBN 9781794594654). I did not have the book. Announcement: <a href="https://mysteriouswritings.com/introduction-to-codes-and-ciphers-plus-20-famous-unsolved-codes-ciphers-and-mysterious-writings-now-available/">mysteriouswritings.com, 2019-05-20</a>. It mentions a $500 hunt, &ldquo;Hidden in Time's Past&rdquo;, and &ldquo;New Special Coded Words from Forrest&rdquo; at the end of the book.</li>
  <li><b>The Fenn coded-words challenges:</b> <a href="https://mysteriouswritings.com/new-forrest-fenn-coded-words-in-the-book-introduction-to-codes-and-ciphers-and-the-solution-to-the-coded-words-in-armchair-treasure-hunts/">&ldquo;New Forrest Fenn Coded Words in the Book Introduction to Codes and Ciphers&rdquo;</a> (2019-06-17). This post also gives the solution to the coded words in Kile's earlier book <i>Armchair Treasure Hunts</i>, which used a Vigen&egrave;re step among others. See also <a href="https://mysteriouswritings.com/?p=9207">&ldquo;A Clue to the Coded Special Words of Forrest Fenn in the Book: Armchair Treasure Hunts&rdquo;</a> (2019-04-01).</li>
  <li><b>Sign-off:</b> Mysterious Writings posts end with &ldquo;Best of luck &hellip; Always Treasure the Adventure!&rdquo;, e.g. <a href="https://mysteriouswritings.com/?p=9396">Forrest Fenn Gold Medallion Treasure Hunt #8 Solution and Winner</a> (2019-04-26). The site also sells a <a href="https://mysteriouswritings.com/product/treasure-the-adventure-christmas-ornament/">&ldquo;Treasure the Adventure&rdquo; ornament</a>.</li>
  <li><b>Data for the attack:</b> the language model was trained on the first 80 million letters of BookCorpusOpen (<a href="https://huggingface.co/datasets/lucadiliello/bookcorpusopen">lucadiliello/bookcorpusopen</a>, shard 0). The word list is Peter Norvig's <a href="https://norvig.com/ngrams/">count_1w.txt</a>, top 50,000 words.</li>
  <li><b>People:</b> u/Wild_Wonder533 (poster), u/AreARedCarrot (plaintext), u/Ok_Confusion7540 (key, error note), Jenny Kile (author of the book), Forrest Fenn (named in the thread and in the book's challenge).</li>
</ul>

<h2 id="transcription">Transcription</h2>
<p>The raw <code>selftext</code> of the post, as stored in the archive:</p>
<div class="src"># sisewep fkpa mgka zyx tigshy sx e dixa alv ezze swtskkmnjgc the keyword is not know, this is from Jenny Kile's book, she does not give the answer and this is driving me crazy I can not figure out the keyword and all the on line code breakers are coming back with nothing, can anyone help</div>
<ul>
  <li>The leading <code>#</code> is Markdown for a heading. It is not part of the cipher. Reddit shows the whole post as one large heading line, and the cipher is its first 11 words.</li>
  <li>The ciphertext is all lower case letters with single spaces. There are no digits, punctuation or hidden Markdown characters. Word lengths: 7 4 4 3 6 2 1 4 3 4 11 = 49 letters.</li>
  <li>The word breaks are the plaintext's word breaks. A Vigen&egrave;re tool that keeps spaces and only enciphers letters gives exactly this look. The one-letter word <code>e</code> has to be <i>a</i> or <i>I</i>.</li>
  <li>The poster's other posts include an &ldquo;alberti cipher&rdquo; question (<a href="https://www.reddit.com/r/Cipher/comments/1ra7v9m/alberti_cipher/">r/Cipher 1ra7v9m</a>, Feb 2026) that may come from the same book. It is not part of this task.</li>
</ul>

<h2 id="why">Why the online solvers came back with nothing</h2>
<details class="spoiler"><summary>statistics (a hint to the key type)</summary><div class="sp-body">
<p>Automatic Vigen&egrave;re solvers (dCode, Boxentriq, guballa.de and the like) look for a short keyword that repeats. Their methods are Kasiski repeats, the index of coincidence per column, and frequency fitting. This ciphertext gives them nothing to work with:</p>
<ul>
  <li><b>No repeats.</b> The ciphertext has no repeated trigram, so Kasiski has no distances to factor.</li>
  <li><b>Index of coincidence</b> {ana["ic"]["ciphertext"]:.4f}. English is about 0.066, random text 0.0385, and a running key with an English key about 0.040. At 49 letters the sampling error is about &plusmn;0.006, so this only says &ldquo;not a simple substitution&rdquo;.</li>
  <li><b>Best repeating key for each period.</b> For each period from 1 to 15, a hill-climb looked for the repeating key whose decryption scores best under an English letter 5-gram model. The same search was run on a shuffled copy of the ciphertext as a control. The real ciphertext is never meaningfully better than the shuffled one. The differences go both ways by 0.2 at most (table below). The true plaintext scores {ana["lm_true_plain_per_letter"]:.2f} per letter. The best repeating-key decryptions reach only &minus;2.8 to &minus;4.0, which is gibberish.</li>
</ul>
<table style="width:auto">
<tr><th>period</th><th>best log-prob / letter (ciphertext)</th><th>same search on shuffled ciphertext</th></tr>
{per_rows}
<tr class="hit"><td>&mdash;</td><td class="mono">{ana["lm_true_plain_per_letter"]:.2f}</td><td>true plaintext, for comparison</td></tr>
</table>
<p>So no repeating keyword produces English. The key is as long as the message, which is what u/Ok_Confusion7540 meant by &ldquo;a running key not a keyword&rdquo;.</p>
</div></details>

<h2 id="check">How the posted answer was checked</h2>
<details class="spoiler"><summary>the check</summary><div class="sp-body">
<p>Subtracting u/AreARedCarrot's plaintext from the ciphertext, letter by letter, gives the key for each of the three Vigen&egrave;re-family conventions:</p>
<table>
<tr><th>convention</th><th>key implied by the posted plaintext</th></tr>
<tr class="hit"><td>Vigen&egrave;re, C = P + K</td><td class="mono">{ana["derived_keys"]["vigenere C=P+K"]}</td></tr>
<tr><td>Beaufort, C = K &minus; P</td><td class="mono">{ana["derived_keys"]["beaufort C=K-P"]}</td></tr>
<tr><td>Variant Beaufort, C = P &minus; K</td><td class="mono">{ana["derived_keys"]["variant  C=P-K"]}</td></tr>
</table>
<p>Only standard Vigen&egrave;re gives a key that reads as English: <b class="mono">best of luck with <span class="bad">i</span>ll that you seek always treasure the adve&hellip;</b>. That is u/Ok_Confusion7540's sentence, with one letter different. Under the key sentence, the posted plaintext re-encrypts to the posted ciphertext in 48 of 49 letters. A plaintext guessed without the right key could not produce a 49-letter key that reads as an English sentence. The key's letters score {ana["lm_true_key_per_letter"]:.2f} per letter under the same model, the same as ordinary English. So the solution is certain.</p>
</div></details>

<h2 id="error">The one wrong letter</h2>
<details class="spoiler"><summary>where it is and what it could be</summary><div class="sp-body">
<table style="width:auto">
<tr><th>position</th><th>cipher</th><th>plain</th><th>key used</th><th>key in the sentence</th></tr>
<tr><td>15 (4th letter of <code>mgka</code>)</td><td class="mono">a</td><td class="mono">s (end<b>s</b>)</td><td class="mono bad">I</td><td class="mono">A (with <b>a</b>ll)</td></tr>
</table>
<ul>
  <li>Decrypting with the sentence as written gives <span class="mono">realize life end<b class="bad">a</b> one minute at a time and live accordingly</span>. Every other letter comes out right.</li>
  <li>To read <i>ends</i>, the 15th ciphertext letter would have to be <code>s</code> (s + A = s), not <code>a</code>. On a QWERTY keyboard <code>a</code> is right next to <code>s</code>. So a typing slip in the ciphertext is the simplest explanation. It could have happened when the book was typeset or when the poster copied the cipher.</li>
  <li>The other possibility is that whoever enciphered it used key letter <b>I</b> at that spot (&ldquo;with ill&rdquo;), for example by misreading a row of the tabula recta. A mistake made during enciphering doesn't spread in a running-key cipher. Each letter stands alone, so one wrong letter spoils only that letter.</li>
  <li>The book page would settle which. I could not see it. u/Ok_Confusion7540 also noticed the error (&ldquo;it has an error in it at some point&rdquo;).</li>
</ul>
</div></details>

<h2 id="attack">Solving it without being told the key</h2>
<details class="spoiler"><summary>a ciphertext-only attack (reproduces most of the answer)</summary><div class="sp-body">
<p>u/AreARedCarrot didn't say how they found it. To check that the cipher can be broken from the ciphertext alone, I ran a standard running-key attack (<code>work/runkey_beam.py</code>):</p>
<ul>
  <li>Assume the plaintext word breaks are the ciphertext's. Each slot then takes an English word of that length from the 50,000 most common words. There are 2&ndash;7,317 candidates per slot.</li>
  <li>The key is whatever each plaintext choice implies. It is scored as unspaced English with a letter 5-gram model (Jelinek-Mercer interpolated, trained on 80 million letters of BookCorpusOpen). The plaintext words are scored by word frequency (weight &beta; = 1).</li>
  <li>A beam search keeps the best 5,000 partial solutions after each word. It runs in about 3 seconds.</li>
</ul>
<table style="width:auto">
<tr><th>after word</th><th>cipher word</th><th>rank of the true answer (plaintext score = word freq.)</th><th>rank (+ 0.3 &times; plaintext letter model)</th></tr>
{beam_rows}
</table>
<p><b>Result.</b> In both settings, the true answer finishes <b>3rd</b> out of 5,000. Words 3&ndash;11, &ldquo;ends one minute at a time and live accordingly&rdquo;, are the same in the top four solutions of both runs. The first word or two are the only real ambiguity. With no context before it, the start of the key is weakly constrained. The top alternatives are:</p>
<table style="width:auto">
<tr><th>first words</th><th>key they imply for letters 1&ndash;11</th></tr>
<tr class="hit"><td class="mono">realize life</td><td class="mono">bestofluckw</td></tr>
<tr><td class="mono">provide file</td><td class="mono">drejoblacew</td></tr>
<tr><td class="mono">require life</td><td class="mono">beckonluckw</td></tr>
<tr><td class="mono">finally life</td><td class="mono">nafeltruckw</td></tr>
<tr><td class="mono">website file</td><td class="mono">wermollacew</td></tr>
</table>
<p>A person reading the key column sees &ldquo;best of luck with &hellip;&rdquo; right away, and that settles it. The search itself is far from noise. On 8 random ciphertexts with the same word lengths, the same search scores &minus;197 to &minus;202 ({", ".join(f"{x:.1f}" for x in nulls)}). The real ciphertext scores &minus;176.7. That is 20&ndash;25 natural-log units better than any of them, a likelihood factor of roughly 10<sup>9</sup> to 10<sup>11</sup>.</p>
<p>The 15th-letter error doesn't hurt the attack. The search simply finds &ldquo;ends&rdquo; with key &ldquo;&hellip;ithi&hellip;&rdquo;, which scores slightly worse than &ldquo;itha&rdquo; but stays in the beam. The 8th word, <code>dixa</code>, is the weakest point. After it the true answer drops to rank about 1,500, because the key there (<code>kalw</code>, from &ldquo;see<b>k alw</b>ays&rdquo;) only makes sense once more key follows. A beam narrower than about 1,500 would lose the answer.</p>
</div></details>

<h2 id="keytable">Full key table</h2>
<details class="spoiler"><summary>key letter for every position, and both letter maps</summary><div class="sp-body">
<p>Standard Vigen&egrave;re: <b>plain = cipher &minus; key (mod 26)</b>, with a = 0 &hellip; z = 25. The key moves on letters only. The key column shows the key that was actually used, as implied by the ciphertext. Where it differs from the sentence, the letter is shown in orange.</p>
<table>
<tr><th>word</th><th>letters</th><th>cipher</th><th>key</th><th>shifts</th><th>plain</th></tr>
{word_table}
</table>
<p class="mono">key used: {kd.upper()}<br>key phrase: {kp.upper()}  (&hellip;NTURE unused)</p>
<h3>Cipher letter &rarr; plain letters (positions)</h3>
<p class="small">A running key has no fixed alphabet. The same cipher letter stands for different plain letters at different positions. Cipher letters that never occur: {absent_c}.</p>
<table>
<tr><th>cipher</th><th>count</th><th>plain letter (positions 1&ndash;49)</th></tr>
{c2p_rows}
</table>
<h3>Plain letter &rarr; cipher letters (positions)</h3>
<p class="small">Plain letters that never occur: {absent_p}.</p>
<table>
<tr><th>plain</th><th>count</th><th>cipher letter (positions 1&ndash;49)</th></tr>
{p2c_rows}
</table>
<p>The general table for any key letter is the tabula recta shown in the visualizer below. Row = key letter, column = plain letter, cell = cipher letter.</p>
</div></details>

<h2 id="viz">Visualizer</h2>
<details class="spoiler"><summary>letter-by-letter decryption with the tabula recta</summary><div class="sp-body">
<p>Hover over or click any column, or use the buttons. The tabula recta highlights the key's row (blue) and the plaintext column (orange). The cell where they cross is the ciphertext letter. Position 15 (orange box) is the wrong letter. Its key row is I, where the sentence has A.</p>
<div class="card">
  <div class="strip" id="strip"></div>
  <div class="row">
    <button id="prev">&larr; prev</button><button id="next">next &rarr;</button><button id="play">&#9654; play</button>
    <span class="explain" id="explain"></span>
  </div>
  <div class="tabwrap"><table class="tab" id="tab"></table></div>
</div>
</div></details>

<h2 id="tool">Encoder / decoder</h2>
<details class="spoiler"><summary>the tool (loaded with the cipher and the key)</summary><div class="sp-body">
<div class="card">
  <label class="field" for="inp">Text</label>
  <textarea id="inp" rows="2"></textarea>
  <label class="field" for="key">Key (any text; only its letters are used, in order, without repeating unless the key runs out)</label>
  <input id="key" type="text" class="wide">
  <div class="row">
    <select id="variant">
      <option value="vigenere">Vigen&egrave;re (C = P + K)</option>
      <option value="beaufort">Beaufort (C = K &minus; P)</option>
      <option value="variant">Variant Beaufort (C = P &minus; K)</option>
    </select>
    <button id="dec">Decrypt</button><button id="enc">Encrypt</button>
  </div>
  <div class="row">
    <button id="ex1">Load the cipher + key sentence</button>
    <button id="ex2">Load the cipher + key as used (&ldquo;ill&rdquo;)</button>
    <button id="ex3">Re-encrypt the answer and compare with the post</button>
  </div>
  <div class="out" id="out"></div>
  <p class="small">If the key is shorter than the text it repeats, as in an ordinary Vigen&egrave;re. Spaces and punctuation are copied through and don't use up key letters. Orange marks letters that differ from the posted ciphertext.</p>
</div>
</div></details>

<h2 id="negative">What was ruled out</h2>
<details class="spoiler"><summary>the list (contains hints)</summary><div class="sp-body">
<ul>
  <li><b>Repeating-keyword Vigen&egrave;re</b>, periods 1&ndash;15: no decryption is meaningfully better than a shuffled-ciphertext control (spoiler table in <a href="#why">&sect;&nbsp;Why the online solvers&hellip;</a>). This is why the poster's online tools found nothing.</li>
  <li><b>Beaufort and variant Beaufort</b> with the posted plaintext give keys that are not language (spoiler table in <a href="#check">&sect;&nbsp;How the posted answer was checked</a>). The cipher is a standard Vigen&egrave;re.</li>
  <li><b>Plaintext errors:</b> none. Only one letter disagrees, and the plaintext word there (<i>ends</i>) is certain from context.</li>
  <li><b>The attack in one line:</b> a ciphertext-only running-key search, run without the key or the answer, recovers the last nine words of the posted plaintext and places the full posted answer 3rd of 5,000. Random ciphertexts of the same shape score far worse.</li>
</ul>
</div></details>

<h2 id="open">Open questions</h2>
<ul>
  <li><b>Is this the book's &ldquo;New Forrest Fenn Coded Words&rdquo; challenge, or a practice exercise?</b> The author's 2019 posts say the Fenn coded words are &ldquo;again found at the end of the book&rdquo; and promise a Fenn Gold Medallion to the first solver who sends a claim. I found no public solution or winner. u/Ok_Confusion7540 first linked the text to Fenn, then withdrew that. A photo of the book page and its surrounding text would settle it.</li>
  <li><b>Where the wrong letter comes from:</b> the printed book, the poster's copying, or the enciphering. Only the book page can tell.</li>
  <li><b>Where the plaintext sentence comes from:</b> web searches found no earlier source for its exact wording. In Kile's earlier book, Fenn &ldquo;gave me the words to encode&rdquo;, so these could be Fenn's words too. That is a guess.</li>
</ul>

<h2 id="files">Files</h2>
<ul>
  <li><code>index.html</code>: this report, built by <code>work/build_report.py</code>.</li>
  <li><code>src/post.json</code>, <code>src/comments.json</code>: archive copies of the post and its comments. <code>src/decoders_*.json</code> are the r/Decoders crosspost. <code>src/op_*.json</code> are the poster's other posts and comments.</li>
  <li><code>work/analyze.py</code> &rarr; <code>results/analyze_output.txt</code>, <code>results/analyze.json</code>: derives the key, finds the wrong letter, and runs the IC, Kasiski and repeating-key tests.</li>
  <li><code>work/runkey_beam.py</code> &rarr; <code>results/beam_B5000_beta1.0_gamma*.{{txt,json}}</code>: the ciphertext-only running-key beam search. It prints scores, ranks and differing words only. <code>work/null_beam.sh</code> &rarr; <code>results/null_beam.txt</code>: the random-ciphertext control.</li>
  <li><code>work/extract_corpus.py</code>, <code>work/build_lm.py</code>: rebuild the letter 5-gram model from BookCorpusOpen. The 43&nbsp;MB model and the 80&nbsp;MB text are not kept in the repo. <code>work/count_1w_top50k.txt</code>: the word list.</li>
</ul>
</main>

<script>
const D = {DATA};
const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
function letters(s) {{ return [...s.toUpperCase()].filter(c => /[A-Z]/.test(c)).map(c => c.charCodeAt(0) - 65); }}
function crypt(text, key, decrypt, variant) {{
  const k = letters(key);
  if (!k.length) return text;
  let i = 0, out = '';
  for (const ch of text) {{
    if (/[A-Za-z]/.test(ch)) {{
      const base = ch === ch.toUpperCase() ? 65 : 97;
      const x = ch.charCodeAt(0) - base, s = k[i % k.length];
      let y;
      if (variant === 'beaufort') y = s - x;
      else if ((variant === 'vigenere') === decrypt) y = x - s;
      else y = x + s;
      out += String.fromCharCode(base + ((y % 26) + 26) % 26);
      i++;
    }} else out += ch;
  }}
  return out;
}}

/* ---------- visualizer ---------- */
const strip = document.getElementById('strip'), tab = document.getElementById('tab'), explain = document.getElementById('explain');
let cols = [], cur = 0, timer = null;
function buildTab() {{
  let h = '<tr><th></th>' + [...A].map((c, j) => `<th data-c="${{j}}">${{c.toLowerCase()}}</th>`).join('') + '</tr>';
  for (let r = 0; r < 26; r++)
    h += `<tr><th data-r="${{r}}">${{A[r]}}</th>` + [...A].map((_, j) => `<td data-r="${{r}}" data-c="${{j}}">${{A[(r + j) % 26].toLowerCase()}}</td>`).join('') + '</tr>';
  tab.innerHTML = h;
}}
function buildStrip() {{
  strip.innerHTML = '<div class="col lab"><span class="c">cipher</span><span class="k">key</span><span class="s">shift</span><span class="p">plain</span></div>';
  let i = 0;
  [...D.ct].forEach(ch => {{
    const d = document.createElement('div');
    if (ch === ' ') {{ d.className = 'col gap'; d.innerHTML = '<span>&nbsp;</span><span>&nbsp;</span><span class="s">&nbsp;</span><span>&nbsp;</span>'; strip.appendChild(d); return; }}
    const k = D.kd[i].toUpperCase(), s = A.indexOf(k), p = D.pt.replace(/ /g, '')[i];
    d.className = 'col' + (D.diff.includes(i) ? ' err' : '');
    d.innerHTML = `<span class="c">${{ch}}</span><span class="k">${{k}}</span><span class="s">${{s}}</span><span class="p">${{p}}</span>`;
    const idx = cols.length;
    cols.push({{ch, k, s, p, el: d, pos: i}});
    d.onclick = () => show(idx); d.onmouseenter = () => show(idx);
    strip.appendChild(d); i++;
  }});
}}
function show(idx) {{
  cur = (idx + cols.length) % cols.length;
  cols.forEach((c, j) => c.el.classList.toggle('cur', j === cur));
  const c = cols[cur], r = c.s, pj = c.p.charCodeAt(0) - 97;
  tab.querySelectorAll('td,th').forEach(el => {{
    el.classList.remove('r', 'cc', 'x');
    const er = el.dataset.r, ec = el.dataset.c;
    if (el.tagName === 'TD') {{
      if (+er === r && +ec === pj) el.classList.add('x');
      else if (+er === r) el.classList.add('r');
      else if (+ec === pj) el.classList.add('cc');
    }} else if ((er !== undefined && +er === r) || (ec !== undefined && +ec === pj)) el.classList.add('x');
  }});
  let msg = `letter ${{c.pos + 1}}: ${{c.ch}} (${{c.ch.charCodeAt(0) - 97}}) − ${{c.k}} (${{c.s}}) = ${{(c.ch.charCodeAt(0) - 97 - c.s + 26) % 26}} → ${{c.p}}`;
  if (D.diff.includes(c.pos)) msg += `   [key sentence has ${{D.kp[c.pos].toUpperCase()}} here → would give ${{A[(c.ch.charCodeAt(0) - 97 - A.indexOf(D.kp[c.pos].toUpperCase()) + 26) % 26].toLowerCase()}}]`;
  explain.textContent = msg;
}}
buildTab(); buildStrip(); show(0);
document.getElementById('prev').onclick = () => show(cur - 1);
document.getElementById('next').onclick = () => show(cur + 1);
document.getElementById('play').onclick = e => {{
  if (timer) {{ clearInterval(timer); timer = null; e.target.innerHTML = '&#9654; play'; return; }}
  e.target.innerHTML = '&#10073;&#10073; pause';
  timer = setInterval(() => show(cur + 1), 800);
}};

/* ---------- encoder / decoder ---------- */
const $ = id => document.getElementById(id);
function esc(s) {{ return s.replace(/[&<>]/g, c => ({{'&':'&amp;','<':'&lt;','>':'&gt;'}})[c]); }}
function compareCT(s) {{
  if (s.length !== D.ct.length) return esc(s);
  return [...s].map((ch, j) => ch.toLowerCase() !== D.ct[j] && /[a-z]/i.test(ch) ? `<mark>${{esc(ch)}}</mark>` : esc(ch)).join('');
}}
function run(decrypt) {{
  const r = crypt($('inp').value, $('key').value, decrypt, $('variant').value);
  $('out').innerHTML = decrypt ? esc(r) : compareCT(r);
}}
$('dec').onclick = () => run(true);
$('enc').onclick = () => run(false);
$('ex1').onclick = () => {{ $('inp').value = D.ct; $('key').value = D.keyPhrase; $('variant').value = 'vigenere'; run(true); }};
$('ex2').onclick = () => {{ $('inp').value = D.ct; $('key').value = D.kd.toUpperCase(); $('variant').value = 'vigenere'; run(true); }};
$('ex3').onclick = () => {{ $('inp').value = D.pt; $('key').value = D.keyPhrase; $('variant').value = 'vigenere'; run(false); }};
$('inp').value = D.ct; $('key').value = D.keyPhrase; run(true);
</script>
</body>
</html>
'''
open('../index.html', 'w').write(page)
print('wrote ../index.html', len(page))
