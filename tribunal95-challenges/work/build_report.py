"""Build index.html for the Tribunal95 Challenge 1-12 report from results/results.json.
Run:  /opt/homebrew/bin/python3.11 -I work/solve_all.py && /opt/homebrew/bin/python3.11 -I work/build_report.py"""
import os, sys, json, html
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
from routes import routes
from ch10_transcription import GRID as CH10
from morse import MORSE
R = json.load(open(os.path.join(ROOT, 'results', 'results.json'), encoding='utf-8'))
R = {int(k): v for k, v in R.items()}
E = html.escape

POSTS = [('q9z3ij', '2021-10-17 13:50'), ('qey5qw', '2021-10-24 18:36'), ('rtigu6', '2022-01-01 12:25'),
         ('sausat', '2022-01-23 14:26'), ('sfnyyn', '2022-01-29 18:13'), ('sl5a14', '2022-02-05 11:54'),
         ('ubkhos', '2022-04-25 12:54'), ('vgiata', '2022-06-20 10:25'), ('w6qu7j', '2022-07-24 08:29'),
         ('xbfwsh', '2022-09-11 11:14'), ('ymogf6', '2022-11-05 08:44'), ('z5dahx', '2022-11-26 17:45')]
def purl(n): return f'https://www.reddit.com/r/codes/comments/{POSTS[n-1][0]}/challenge_{n}/'
def curl(n, cid): return purl(n) + cid + '/'
def U(name): return f'<a href="https://www.reddit.com/user/{name}/">u/{name}</a>'
def C(n, cid, name, when): return f'{U(name)} (<a href="{curl(n, cid)}">comment {cid}</a>, {when} UTC)'
def pre(s, cls='mono'): return f'<pre class="{cls}">{E(s)}</pre>'
def excerpt(n, pid, k=600):
    t = open(os.path.join(ROOT, 'results', 'posts', f'ch{n:02d}_{pid}.txt'), encoding='utf-8').read()
    blocks = [l.strip() for l in t.split('\n') if l.startswith('    ') and l.strip()]
    s = '\n'.join(blocks)
    return s if len(s) <= k else s[:k] + f' … [{len(s):,} characters in total]'

# ---------------- data for the visualizers ----------------
r6 = R[6]
tri_cells = [(r, c) for r in range(13) for c in range(r + 1)]
tri_letters = r6['braille'].split(' ')[0]
colsrev = sorted(tri_cells, key=lambda x: (x[1], -x[0]))
tri_order = [tri_cells.index(p) for p in colsrev]          # reading order as indices into row order
rt = routes(11, 11); W = rt['rows']; P = rt['sp_bl_cw_out']; blanks = {tuple(b) for b in r6['blanks']}
cells = [q for q in W if q not in blanks]; g = dict(zip(cells, r6['spiral_ct']))
sp_grid = [[g.get((r, c), '') for c in range(11)] for r in range(11)]
sp_path = [[r, c] for (r, c) in P if (r, c) in g]
ch10 = [[g_, col, bar] for row in CH10 for g_, col, bar in row]
WAK = dict(S='J', T='C', H='O', K='c', Z='Q', E='D', M='M', G='E', P='W', A='N', Y='Y', L='P', F='R', W='V',
           D='K', d='Z', O='F', X='I', V='t', R='B', Q='U', U='A', N='L', u='D'); WAK['8'] = 'H'; WAK['3'] = 'G'
DATA = dict(tri=tri_letters, triOrder=tri_order, spGrid=sp_grid, spPath=sp_path, ch10=ch10, wak=WAK,
            ch7=R[7]['grid'], morse=MORSE)

# ---------------- summary table ----------------
SUM = [
 (1, 'solved, OP-confirmed', 'EMPTY', 'u/Aroktyoe'),
 (2, 'decrypted; answer not confirmed', 'born 1326 (proleptic Gregorian; 2318 if a future year is meant)', 'u/Seppukki, u/fbastage (old wording)'),
 (3, 'solved (answer not confirmed)', 'W (the end of "rainbow", the start of "war")', 'u/Talvux (most of the decode)'),
 (4, 'decrypted; answer not confirmed', 'Magnus the Good, born 1024: a cross (with a ring at its centre) on the reverse', 'u/Aroktyoe'),
 (5, 'solved, OP-confirmed', '11 (clock arithmetic)', 'u/opfromthestart, u/Aroktyoe'),
 (6, 'fully decrypted here; answer not confirmed', 'loaf riddle + "VIGNERE SECRET - ENIGMA"', 'u/theDeliciouspatch (Braille)'),
 (7, 'unsolved', 'QR text found; 9x9 ring grid not read', 'u/Puzzleheaded_Cup_571, u/Mindraker'),
 (8, 'unsolved', 'Blowfish ciphertext; key ("S Key") unknown', 'u/LiaVl, u/codewarrior0, u/YefimShifrin'),
 (9, 'unsolved', 'Aztec code + LSB text; hint "CLUES IN PHASES: 1 TICK-TOCK 2 TAP 3 PHI…"', 'u/YefimShifrin, u/EZice'),
 (10, 'partly solved', 'colours = "WAKANDA SHIFTED BY GRAHAMS NUMB(ER)", overbars = "001A-222Z"; glyph text unread', 'u/YefimShifrin, u/codewarrior0'),
 (11, 'partly solved', 'zero-width → NATO → 151 words → π-digit letters + "CLUE DI(G)RAPH"', 'u/PotatoKingTheVII, u/codewarrior0'),
 (12, 'partly solved', 'Morse bits → QWERTY → spammimic password "Nagasaki" → "CLUE SECRET VIGENERE REVERSE"', 'nobody commented'),
]
def status_cls(s):
    return 'ok' if s.startswith('solved') or s.startswith('fully') else ('no' if s == 'unsolved' else 'part')
sumrows = ''.join(
    f'<tr><td><a href="#ch{n}">Challenge {n}</a></td><td class="num">{POSTS[n-1][1][:10]}</td>'
    f'<td class="{status_cls(s)}">{E(s)}</td><td>{E(a)}</td><td>{E(c)}</td></tr>' for n, s, a, c in SUM)

r1, r2, r3, r4, r5, r7, r8, r9, r10, r11, r12 = (R[i] for i in (1, 2, 3, 4, 5, 7, 8, 9, 10, 11, 12))
cand2 = ''.join(f'<tr><td class="num">{c["year"]}</td><td>{c["calendar"]}</td><td class="num">{c["born"]}</td></tr>' for c in r2['candidates'])

morse_rows = ''.join(f'<tr><td class="num">{E(v)}</td><td class="mono">{E(k)}</td></tr>' for k, v in sorted(MORSE.items(), key=lambda kv: kv[1]))
qw_rows = ''.join(f'<td class="mono">{a}</td>' for a in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ')
qw_rows2 = ''.join(f'<td class="mono">{q}</td>' for q in 'QWERTYUIOPASDFGHJKLZXCVBNM')
atb_rows = ''.join(f'<td class="mono">{chr(90 - i)}</td>' for i in range(26))
tern_rows = ''.join(f'<tr><td class="mono">{chr(65+i-1) if i else "␣"}</td><td class="mono">{i//9}{(i//3)%3}{i%3}</td>'
                    f'<td class="mono">{"RGB"[i//9]}{"RGB"[(i//3)%3]}{"RGB"[i%3]}</td></tr>' for i in range(27))
braille_letters = 'abcdefghijklmnopqrstuvwxyz'
BR = {'a':1,'b':12,'c':14,'d':145,'e':15,'f':124,'g':1245,'h':125,'i':24,'j':245,'k':13,'l':123,'m':134,'n':1345,'o':135,'p':1234,'q':12345,'r':1235,'s':234,'t':2345,'u':136,'v':1236,'w':2456,'x':1346,'y':13456,'z':1356}
def bcell(d):
    v = 0
    for x in str(d): v |= 1 << (int(x) - 1)
    return chr(0x2800 + v)
br_rows = ''.join(f'<td class="mono big">{bcell(BR[c])}<br>{c}</td>' for c in braille_letters)
wak_seen = {}
for r in range(9):
    for c in range(9):
        wak_seen.setdefault(CH10[r][c][0], []).append(f'r{r+1}c{c+1}')
wak_rows = ''.join(f'<tr><td><img src="img/ch10_cells/{v[0]}.jpg" width="46" alt="glyph {E(k)}"></td><td class="mono">{E(k)}</td>'
                   f'<td class="mono big">{WAK[k]}</td><td class="num">{len(v)}</td><td class="small">{", ".join(v)}</td></tr>'
                   for k, v in sorted(wak_seen.items(), key=lambda kv: WAK[kv[0]].upper()))

html_out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>u/Tribunal95's Challenge 1–12 (r/codes): 6 answered, 6 still open</title>
<style>
  :root {{
    --bg:#fafaf8; --fg:#1d1d1b; --muted:#666662; --line:#dcdcd4; --card:#fff;
    --accent:#0b6e4f; --accent-bg:#e3f3ec; --warn:#a4400f; --warn-bg:#fbeadf; --part:#8a6d00;
    --hl:#e0452b; --hl2:#6a4ce2;
    --mono: Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace;
  }}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
  main{{max-width:1100px;margin:0 auto;padding:32px 20px 80px}}
  h1{{font-size:1.6rem;margin:0 0 4px;line-height:1.25}}
  h2{{font-size:1.25rem;margin:44px 0 8px;padding-top:10px;border-top:1px solid var(--line)}}
  h3{{font-size:1.02rem;margin:22px 0 6px}}
  p{{margin:8px 0}} .sub{{color:var(--muted);margin-bottom:18px}}
  code,.mono{{font-family:var(--mono);font-size:.9em}}
  pre.mono{{white-space:pre-wrap;word-break:break-all;background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 10px;margin:6px 0;max-height:260px;overflow:auto}}
  a{{color:var(--accent)}}
  .card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}}
  .status{{background:var(--accent-bg);border-color:var(--accent)}}
  .status .big{{font-size:1.1rem;font-weight:650;line-height:1.45}}
  .label{{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}}
  table{{border-collapse:collapse;font-size:.9rem}}
  th,td{{border-bottom:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:top}}
  th{{color:var(--muted);font-weight:600}}
  td.num,th.num{{text-align:right;font-variant-numeric:tabular-nums;font-family:var(--mono);white-space:nowrap}}
  td.big{{font-size:1.2rem;text-align:center}}
  ul,ol{{margin:6px 0 6px 22px;padding:0}} li{{margin:4px 0}}
  .small{{font-size:.86rem;color:var(--muted)}}
  details{{margin:8px 0}} summary{{cursor:pointer;color:var(--muted);font-size:.92rem}}
  .btn{{font:inherit;font-size:.88rem;padding:4px 12px;border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:6px;cursor:pointer}}
  .btn:hover{{border-color:var(--accent)}} .btn.on{{border-color:var(--accent);background:var(--accent-bg)}}
  .row{{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin:8px 0}}
  input[type=text],textarea,select{{font-family:var(--mono);font-size:.85rem;background:var(--bg);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:5px 8px}}
  input[type=range]{{flex:1;min-width:160px}}
  textarea{{width:100%;min-height:70px;resize:vertical}}
  nav.toc{{font-size:.92rem;columns:2;column-gap:30px}} nav.toc a{{display:block;margin:2px 0}}
  @media (max-width:700px){{nav.toc{{columns:1}}}}
  .ok{{color:var(--accent);font-weight:650}} .no{{color:var(--warn);font-weight:650}} .part{{color:var(--part);font-weight:650}}
  figure{{margin:10px 0}} figcaption{{font-size:.85rem;color:var(--muted);margin-top:4px}}
  .imgrow{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}}
  .imgrow img{{width:100%;height:auto;border:1px solid var(--line);border-radius:8px;display:block;background:#fff}}
  .scroll{{overflow-x:auto}}
  .grid{{border-collapse:collapse;font-family:var(--mono)}}
  .grid td{{width:28px;height:28px;text-align:center;border:1px solid var(--line);padding:0;font-size:.85rem}}
  .grid td.blank{{background:#eee}} .grid td.done{{background:var(--accent-bg)}} .grid td.cur{{background:var(--hl);color:#fff}}
  .tri td{{border:none}} .tri td.cellc{{border:1px solid var(--line)}}
  .g10 td{{width:64px;height:70px;position:relative;padding:0;border:1px solid var(--line)}}
  .g10 img{{width:62px;height:66px;object-fit:cover;display:block;opacity:.9}}
  .g10 span{{position:absolute;right:2px;bottom:1px;font:700 13px var(--mono);background:rgba(255,255,255,.85);padding:0 3px;border-radius:3px}}
  .ans{{background:var(--accent-bg);border:1px solid var(--accent);border-radius:8px;padding:8px 12px;margin:10px 0}}
  .open{{background:var(--warn-bg);border:1px solid var(--warn);border-radius:8px;padding:8px 12px;margin:10px 0}}
  .ring0{{background:#fde2dc}} .ring1{{background:#e5def8}} .ring2{{background:#dcefe6}} .ring3{{background:#fff1c2}} .ring4{{background:#ddd}}
</style>
</head>
<body><main>
<h1>u/Tribunal95's "Challenge 1" to "Challenge 12" on r/codes</h1>
<p class="sub">Twelve puzzle posts, October 2021 to November 2022. This page re-checks the solutions others found, solves what it can, and records where the rest stand.</p>

<div class="card status">
  <div class="label">Result</div>
  <div class="big">Partly solved. Challenges 1 and 5 were already solved and the original poster (OP) confirmed them; both are re-checked here. Challenges 2, 3, 4 and 6 are fully decrypted here, but the OP never confirmed their final answers. Challenges 10, 11 and 12 are partly peeled. Challenges 7, 8 and 9 are still open.</div>
  <p>The clearest new result is in Challenge 6. Its three sections decode to the riddle "five loaves of bread, each supposed to weigh ten grams, one has expired…". The third section is an 8,000-character block. Read as a 20 × 20 × 20 cube, its main diagonal spells <b>VIGNERE SECRET - ENIGMA</b>. In Challenge 10 the coloured glyph grid carries two hidden messages. The colours, read as base-3 digits, spell <b>WAKANDA SHIFTED BY GRAHAMS NUMB(ER)</b>. The overbars, read as 8-bit ASCII, spell <b>001A-222Z</b>, which is the key to the colour code. The glyphs are letters from the Wakandan alphabet of the <i>Black Panther</i> film, but their plaintext is not yet readable.</p>
  <div class="scroll"><table>
   <tr><th>post</th><th class="num">posted (UTC)</th><th>status</th><th>answer / furthest layer</th><th>credit</th></tr>
   {sumrows}
  </table></div>
</div>

<nav class="toc card">
 <div class="label">Contents</div>
 <a href="#ch1">1. Challenge 1: Morse ×3, reverse, shift, anagrams</a>
 <a href="#ch2">2. Challenge 2: nested Morse + every third letter</a>
 <a href="#ch3">3. Challenge 3: two kinds of semicolon</a>
 <a href="#ch4">4. Challenge 4: Vigenère date key, Atbash + QWERTY, Lorem-ipsum Morse</a>
 <a href="#ch5">5. Challenge 5: i / і binary, Morse words, π shift</a>
 <a href="#ch6">6. Challenge 6: Braille triangle, tap-code spiral, cube diagonal</a>
 <a href="#ch7">7. Challenge 7: QR code, 9 × 9 ring grid</a>
 <a href="#ch8">8. Challenge 8: termials + Blowfish</a>
 <a href="#ch9">9. Challenge 9: Aztec code + LSB</a>
 <a href="#ch10">10. Challenge 10: colours, overbars, Wakandan glyphs</a>
 <a href="#ch11">11. Challenge 11: zero-width NATO words + π</a>
 <a href="#ch12">12. Challenge 12: spammimic + QWERTY</a>
 <a href="#viz">13. Visualizers</a>
 <a href="#tables">14. Key tables</a>
 <a href="#tool">15. Encoder / decoder</a>
 <a href="#how">16. How it was found, dead ends</a>
 <a href="#sources">17. Sources and credits</a>
 <a href="#open">18. Open questions</a>
</nav>

<p class="small">Comments were recovered from Wayback Machine snapshots of the threads, because the Reddit archive APIs were unavailable. Every post ends with "V sbyybjrq gur ehyrf", which is ROT13 for "I followed the rules". Full transcriptions of every post are in <code>results/posts/</code>, and every layer below is recomputed by <code>work/solve_all.py</code> into <code>results/results.json</code>.</p>

<h2 id="ch1">1. Challenge 1</h2>
<p><a href="{purl(1)}">Post</a> by {U('Tribunal95')}, {POSTS[0][1]} UTC. The post is one block of about 29,000 dots, dashes and slashes (<a href="results/posts/ch01_q9z3ij.txt">full transcription</a>).</p>
{pre(excerpt(1,'q9z3ij',300))}
<ol>
 <li>Decode the Morse 3 times; each layer is itself written in Morse. The last layer is:{pre(r1['final_layer'])}</li>
 <li>Do what the trailing word says (REVERSE): reverse the string. It now ends with "SHIFT BY THREE".</li>
 <li>Shift the rest back by 3 (ROT-23). It now ends with "UNSCRAMBLE":{pre(r1['rot23'])}</li>
 <li>Unscramble each word. Each word is an anagram of the matching word in u/Aroktyoe's reading. Checked by machine: <span class="{'ok' if r1['anagram_check'] else 'no'}">{'all words match' if r1['anagram_check'] else 'mismatch'}</span>.
 <blockquote>{E(r1['riddle'])}</blockquote></li>
</ol>
<div class="ans"><b>Answer: EMPTY.</b> Credit: {C(1,'hgzhtu6','Aroktyoe','2021-10-17 14:07')}. The OP confirmed it ("That's correct. Kudos for completing it!", <a href="{curl(1,'hgzm6jd')}">hgzm6jd</a>, 14:41 UTC). {U('arashisenko')} remarked that it was solved within the hour.</div>

<h2 id="ch2">2. Challenge 2</h2>
<p><a href="{purl(2)}">Post</a>, {POSTS[1][1]} UTC. It has two blocks: a 410-character line of letters, digits and punctuation, and 10,308 characters of Morse (<a href="results/posts/ch02_qey5qw.txt">transcription</a>).</p>
{pre(excerpt(2,'qey5qw',400))}
<ol>
 <li>The Morse block is nested to mixed depths. Some tokens are already letters, while others are Morse of Morse of Morse. Decoding repeatedly and keeping the tokens that are already decoded settles after {len(r2['morse_layers'])} passes on:{pre(r2['morse_layers'][-1])}</li>
 <li>"CLUE: GRID" plus the "1TO3": write it in rows of 3 and read each row backwards. That gives <code>{E(r2['instruction'])}</code> (rows: <code>{E(' '.join(r2['instruction_rows']))}</code>).</li>
 <li>Apply that to the first block: take every third character, starting with the third, then ROT13:{pre(r2['riddle'])}</li>
</ol>
<p>A riddle answers in the usual way. Today is 1 January, a Thursday. "Last Tuesday", 30 December, I was 28. My birthday is 31 December, so I turned 29 the next day and turn 30 at the end of this year. "Next year I will be running for 32" means I turn 31 next year, in my 32nd year. So I was born in (this year − 30). "This year" must be a leap year with strictly increasing digits that begins on a Thursday. All four-digit candidates:</p>
<table><tr><th class="num">this year</th><th>calendar</th><th class="num">born</th></tr>{cand2}</table>
<div class="ans"><b>Most likely answer: 1326</b>, if 1356 is taken in the proleptic Gregorian calendar that most software uses. Other readings give 2318 (a future 2348), or 1426 and 1538 in the Julian calendar. The OP never confirmed an answer. Credit for the method: {C(2,'hhwj51w','Seppukki','2021-10-24 20:13')} decoded the Morse to KATVEEYREIHT…; {C(2,'hhxmkf7','fbastage','2021-10-25 01:19')} found "width 3, read in reverse" and the riddle. That riddle was the earlier wording "last <i>Thursday</i>". The OP then edited the post "to remove ambiguities" (<a href="{curl(2,'hhywk2z')}">hhywk2z</a>, 2021-10-25 10:16), and the current text says "last <i>Tuesday</i>".</div>

<h2 id="ch3">3. Challenge 3</h2>
<p><a href="{purl(3)}">Post</a>, {POSTS[2][1]} UTC. It is a block of semicolons of two different kinds (<a href="results/posts/ch03_rtigu6.txt">transcription</a>).</p>
<ol>
 <li>U+003B (the ordinary semicolon) is a dot, and U+037E (the Greek question mark, which looks the same) is a dash. Decode the Morse twice:{pre(r3['layers'][-1])}</li>
 <li>"SQUARE GRID": the {len(r3['grid_text'])} characters fill an {r3['side']}×{r3['side']} square. Write them in rows and read down the columns:{pre(r3['plaintext'])}</li>
</ol>
<div class="ans"><b>Answer: the letter W.</b> W is found at the end of "rainbow", and it is how "war" begins. This is my reading; the OP did not confirm it. {C(3,'hr0e71l','Talvux','2022-01-03 01:00')} got the same chain but read "AT THE ENBOW". The OP replied that "there were a few characters missing" (<a href="{curl(3,'hr1lnax')}">hr1lnax</a>). The full sentence reads "END OF A RAINBOW".</div>

<h2 id="ch4">4. Challenge 4</h2>
<p><a href="{purl(4)}">Post</a>, {POSTS[3][1]} UTC. It has three paragraphs (<a href="results/posts/ch04_sausat.txt">transcription</a>).</p>
{pre(excerpt(4,'sausat',1300))}
<ol>
 <li><b>Paragraph 3</b> is a Lorem-ipsum line whose spacing and punctuation carry Morse. One space after a word is a dot, two spaces are a dash, a comma ends a letter, and a full stop ends a word. It reads <code>{E(r4['lorem'])}</code>.</li>
 <li><b>Paragraph 2</b>: apply Atbash, then read each letter's position on the QWERTY keyboard (Q=A, W=B, … M=Z). This fits all 19 distinct letters without exception:{pre(r4['p2'])}</li>
 <li><b>Paragraph 1</b>: the "event in Dallas, Texas that changed the world" is the Kennedy assassination, 22-11-1963. Shift each letter back by the digits 2 2 1 1 1 9 6 3 in turn, a Vigenère key that u/Aroktyoe wrote as "ccbbbjgd":{pre(r4['p1'])}</li>
</ol>
<p>8² = 4³ = 64 is the only square that is also a cube in this range. 2⁴ = 4² = 16 is the only value a<sup>b</sup> = b<sup>a</sup> gives for two unequal integers. 64 × 16 = <b>1024</b>, the year Magnus the Good was born. Magnus was king of Norway from 1035 and of Denmark from 1042, so he "ruled over two countries at once". His Danish penny, struck at Lund, has a long cross on the reverse with a small ring (annulet) at its centre.</p>
<figure style="max-width:520px"><img src="img/ch04_magnus_coin.jpg" alt="Engraving of a Magnus the Good coin, obverse and reverse" style="width:100%;border:1px solid var(--line);border-radius:8px">
<figcaption>Engraving of a Magnus the Good penny (<a href="https://commons.wikimedia.org/wiki/File:Magnus_den_gode_mynt_p.jpg">Wikimedia Commons, Magnus_den_gode_mynt_p.jpg</a>). The reverse (right) shows the cross with a ring at its centre.</figcaption></figure>
<div class="ans"><b>Probable answer: a cross</b>, with a small ring where its arms meet. The OP did not confirm this. Plaintext credit: {C(4,'htvuqal','Aroktyoe','2022-01-23 14:49')}. He solved paragraph 2 as a general substitution, and the OP hinted that the third section was the intended key (<a href="{curl(4,'htvwhrq')}">htvwhrq</a>). The Atbash + QWERTY reading of paragraph 2 is new here.</div>
<div class="open">Paragraph 2 ends with "Vsgc - ka, xb, vc, md, ce, nf". "Vsgc" probably stands for "Clue", but the six pairs are not decoded. I tried the date shift at every offset, ROT13 and Atbash; none of them gave readable text.</div>

<h2 id="ch5">5. Challenge 5</h2>
<p><a href="{purl(5)}">Post</a>, {POSTS[4][1]} UTC. It is a wall of the Latin letter <code>i</code> and the Cyrillic letter <code>і</code> (U+0456), which look identical (<a href="results/posts/ch05_sfnyyn.txt">transcription</a>).</p>
<ol>
 <li>Read i = 0 and і = 1 as {r5['bits']:,} bits, which make ASCII text. Apply ROT13 to get words like "dot dash slash", which spell out Morse. Decode the Morse {r5['morse_layers']} times:{pre(r5['ciphertext'])}</li>
 <li>Shift each letter back by the next digit of π (3, 1, 4, 1, 5, 9, …):{pre(r5['plaintext'])}</li>
</ol>
<div class="ans"><b>Answer: 11.</b> The sums only work on a 12-hour clock: 8 + 7 = 3, 8 − 7 = 1, so 7 − 8 = 11. Credit: {C(5,'husu6d4','opfromthestart','2022-01-30 02:30')}, which the OP confirmed ("That's correct, kudos!", <a href="{curl(5,'huvtbcq')}">huvtbcq</a>). {C(5,'hur1qm3','Aroktyoe','2022-01-29 18:47')} found the whole decoding chain first but answered −1, which the OP rejected.</div>

<h2 id="ch6">6. Challenge 6</h2>
<p><a href="{purl(6)}">Post</a>, {POSTS[5][1]} UTC. It has three blocks: Braille, groups of dots, and an 8,000-character Base64-like block followed by "CLUE: DIAGONAL" (<a href="results/posts/ch06_sl5a14.txt">transcription</a>).</p>
{pre(excerpt(6,'sl5a14',700))}
<h3>Section 1: Braille in a triangle</h3>
<p>Braille → <code>{E(r6['braille'])}</code>. {C(6,'hvpacbo','theDeliciouspatch','2022-02-05 14:42')} got this far. The OP replied that the last character, Δ, "is the clue" (<a href="{curl(6,'hvpparq')}">hvpparq</a>). The 91 letters are the triangular number T(13). Write them in rows of 1, 2, …, 13, then read each column from the bottom up, left to right:</p>
{pre(r6['half1'])}
<h3>Section 2: tap code in a spiral</h3>
<p>The dot groups are tap code. In the 5 × 5 square, C also stands for K. The section decodes to 117 letters, then "CLUE SPIRAL":</p>
{pre(r6['tap'])}
<p>Write the 117 letters row by row into an 11 × 11 square, skipping four empty cells at (3,3), (8,5), (9,11) and (11,1). Then read along the clockwise spiral from the centre out to the bottom-left corner. That gives, exactly:</p>
{pre(r6['half2'])}
<p class="small">The four empty cells were found by hill-climbing on English quadgram scores (−10.00), then completed by exhaustive search. The result matches 117 of 117 letters. The four cells are not in a regular pattern, so the OP's hand-drawn spiral probably had gaps.</p>
<h3>Section 3: diagonal of a cube</h3>
<p>8,000 = 20³. Treat the block as a 20 × 20 × 20 cube and take the main diagonal (every 421st character, 421 = 400 + 20 + 1). It reads <b><code>{E(r6['cube_diagonal'])}</code></b>, with "VIGENERE" misspelled. None of the 2-D diagonals of the block's rectangular shapes read as text. The rest of the block is random filler: 63 symbols spread almost evenly, and it does not decode as Base64.</p>
<div class="ans"><b>Decryption complete:</b> "First half - you have five loaves of bread and each one is supposed to weigh ten grams. One of them is expired and … Last section weighs different from the rest. There is also a numeric weighing scale that can only be used once. Identify which loaf has expired." Then: "Vigenère secret: ENIGMA". The usual answer to the riddle is to cut the loaves into sections and take 1 section from loaf 1, 2 from loaf 2, … 5 from loaf 5. One weighing then shows the shortfall, and the size of the shortfall points to the loaf. The OP gave no final answer. "ENIGMA" may be the "secret" that a later challenge (12) asks for.</div>

<h2 id="ch7">7. Challenge 7</h2>
<p><a href="{purl(7)}">Post</a>, {POSTS[6][1]} UTC. It is an image of dots of two sizes, edited twice (on 4 May and 12 May 2022). Three image versions show in the snapshots; only the last could be downloaded.</p>
<div class="imgrow"><figure><img src="img/ch07_qr_original.png" alt="Challenge 7 dot image"><figcaption>The posted image (current version).</figcaption></figure>
<figure><img src="img/ch07_qr_rebuilt.png" alt="QR rebuilt from the dots"><figcaption>Rebuilt as a 53 × 53 QR grid (dots → dark modules).</figcaption></figure></div>
<p>The QR decodes to (current image):</p>{pre(r7['qr'])}
<p>{C(7,'i682qtw','Puzzleheaded_Cup_571','2022-04-26 03:52')} scanned the first version and got almost the same 81 characters, ending "CLUE: COUNT". {C(7,'i673iys','Mindraker','2022-04-25 23:29')} had spotted that it was a QR code. The 81 characters fill a 9 × 9 grid. Every ring of that grid starts its sides with an X, so read as a clockwise spiral the grid splits into words:</p>
{pre(' '.join(r7['spiral_words']))}
<div class="open">Unsolved. The ring words have a strong pattern: the outer ring is "n,:EC" + 2 characters, the next ring "nnL" + 2, the next "U" + 2, and the inner ring 1 character each. The meaning is not found. Neither the big dots nor the small dots alone decode as a QR code, and ASCII shifts of any of the 30+ reading orders do not give readable text.</div>

<h2 id="ch8">8. Challenge 8</h2>
<p><a href="{purl(8)}">Post</a>, {POSTS[7][1]} UTC. It is a 927-digit number followed by "HINT: S Key".</p>
<ol>
 <li>Read the digits in threes as decimal ASCII. As {U('YefimShifrin')} hinted, "good things come in threes" (<a href="{curl(8,'id2trz3')}">id2trz3</a>). The text ends with "CLUE:TERMIALS".</li>
 <li>The termials are 1, 3, 6, 10, … (the triangular numbers). The characters at termial positions spell <code>{E(r8['termial_text'])}</code>. Reversed, "hsifwolb" is BLOWFISH. {U('LiaVl')} asked if TERMIALS was a typo, and the OP said no (<a href="{curl(8,'id1yhb2')}">id1yhb2</a>).</li>
 <li>The other {len(r8['hex'])} characters are hex, a {r8['ct_bytes']}-byte ciphertext (17 Blowfish blocks):{pre(r8['hex'])}</li>
</ol>
<div class="open">Unsolved: the Blowfish key is unknown. I tried 486 keys in ECB, CBC with a zero IV, and CBC with the first block as IV. The keys included every word in the post, "puzzle", "blowfish", "hsifwolb", "termials", "S", "skey", "S/KEY", "Tribunal95", "I followed the rules", their reversals and their Shift-key forms. The best result was only 51% printable bytes. {C(8,'id1rzac','codewarrior0','2022-06-20 11:46')} also found no key, IV or mode in the post. "S Key" could mean the S/KEY one-time-password scheme, the Shift key, or something else.</div>

<h2 id="ch9">9. Challenge 9</h2>
<p><a href="{purl(9)}">Post</a>, {POSTS[8][1]} UTC. It is a single Aztec code.</p>
<div class="imgrow" style="max-width:300px"><figure><img src="img/ch09_aztec.png" alt="Challenge 9 Aztec code"><figcaption>Challenge 9 image</figcaption></figure></div>
<p>The Aztec code decodes to 744 tokens made of 5 symbols <code>/ - // -/ \\</code>, with counts {E(json.dumps(r9['aztec_tokens']))}, then <code>{E(r9['aztec_clue'])}</code>. Credit for the scan: {C(9,'ihh4tg2','YefimShifrin','2022-07-24 18:06')}. {C(9,'ihh6a5e','EZice','2022-07-24 18:16')} found text in the least-significant bits of the image (b1, rgb, lsb, xy), and it is reproduced here:</p>
{pre(r9['lsb'])}
<p>Reverse it and take every second character. One of the two streams is nearly plain English:</p>
{pre(r9['stream_odd_rev'] + chr(10) + r9['stream_even_rev'])}
<div class="open">Unsolved. The first stream reads roughly "CLUES IN PHASES: 1 TICK-TOCK 2 TAP 3 PHI…". That suggests three stages, perhaps Morse (tick-tock), tap code and π, but the other stream and the 744-token body are not decoded. Five symbols suggest a base-5 / Polybius pairing, but I did not find one that reads.</div>

<h2 id="ch10">10. Challenge 10</h2>
<p><a href="{purl(10)}">Post</a>, {POSTS[9][1]} UTC. It is a 9 × 9 grid of hand-drawn glyphs in red, green and blue, some with an overbar. The image was replaced on 15 September 2022 (<a href="{curl(10,'ioi3m04')}">ioi3m04</a>), and this is the current version.</p>
<div class="imgrow" style="max-width:520px"><figure><img src="img/ch10_grid.jpg" alt="Challenge 10 glyph grid"><figcaption>Challenge 10 (current image)</figcaption></figure></div>
<ol>
 <li><b>Overbars.</b> Read row by row, a bar is 1 and no bar is 0. In groups of 8 that gives the ASCII <code>{E(r10['bar_text'].rstrip(chr(0)))}</code>. This is the key to the colour code: A = 001 … Z = 222 in base 3. {C(10,'ioej1as','codewarrior0','2022-09-14 14:51')} had proposed the 8-column reading of an earlier transcription.</li>
 <li><b>Colours.</b> R = 0, G = 1, B = 2. Take the colours three cells at a time; each triple is a base-3 number, a letter. That gives <b><code>{E(r10['colour_text'])}</code></b>, that is, "Wakanda shifted by Graham's number". It is cut off at 27 letters, because 81 cells ÷ 3 = 27.</li>
 <li><b>Glyphs.</b> The glyphs are the Wakandan alphabet from <i>Black Panther</i>: the "Wakanda Forever" font by Adam Shady, as charted by <a href="https://www.omniglot.com/conscripts/wakandan.htm">Omniglot</a> and <a href="https://www.dcode.fr/wakanda-alphabet">dCode</a>. 24 of the 26 letters occur. Transliterated:{pre(' '.join(r10['wakandan'][i:i+9] for i in range(0,81,9)))}</li>
</ol>
<p>Graham's number G is a tower of 3s, and its exponent is itself a power of 3. Since 3³ = 27 ≡ 1 (mod 26), G ≡ 1 (mod 26). So "shifted by Graham's number" should mean a Caesar shift of ±1:</p>
{pre('−1: ' + r10['wakandan_minus1'] + chr(10) + '+1: ' + r10['wakandan_plus1'])}
<div class="open">The glyph layer is not yet read. Shifts of ±1 and all other 26 shifts fail, over 40 reading orders. So do shifts by the digits of Graham's number: its last 400 digits are known and are computed in <code>work/graham.py</code>, and I tried every offset, both directions and both signs. A general substitution solver fails too. The letter text has an index of coincidence of 0.045, which is low for an 81-letter monoalphabetic English text. So either some glyphs are misread, or the shift is not a plain Caesar shift. Credits for the transcriptions: {C(10,'inzaa5i','YefimShifrin','2022-09-11 12:38')} and {C(10,'io3kzs3','codewarrior0','2022-09-12 08:17')}. The OP replied that "the transcripts … do a pretty good job on transliterating not just the characters but also other clues" (<a href="{curl(10,'iodby3p')}">iodby3p</a>).</div>

<h2 id="ch11">11. Challenge 11</h2>
<p><a href="{purl(11)}">Post</a>, {POSTS[10][1]} UTC. It links to <a href="https://pastebin.com/VT1fr5aV">pastebin VT1fr5aV</a>, a 218 KB paste. The paste holds a few hundred characters of random English sentences, with {r11['zw_counts']['200c']:,} U+200C, {r11['zw_counts']['200b']:,} U+200B and {r11['zw_counts']['2060']:,} U+2060 characters hidden among them.</p>
<ol>
 <li>U+200B = 0, U+200C = 1, U+2060 = word break. The bits make ASCII text in the NATO phonetic alphabet. Credit: {C(11,'iv5d7wo','PotatoKingTheVII','2022-11-05 13:03')}. {U('FrigopieYT')} noticed that the file size gave this away (<a href="{curl(11,'iv4yrd6')}">iv4yrd6</a>).{pre(r11['nato_sample'] + ' …')}</li>
 <li>Taking the first letter of each NATO word gives {r11['n_words']} dictionary words separated by " - " (<code>{E(' '.join(r11['words_sample']))} …</code>). The last word is <code>{E(r11['last_word'])}</code>, "CLUE: ARCHIMEDES' CONSTANT". {C(11,'iv5f7ul','codewarrior0','2022-11-05 13:21')} pointed at the last word and the crib CLUE.</li>
 <li>π: from word <i>k</i>, take the letter at position given by the <i>k</i>-th digit of π (3, 1, 4, 1, 5, …). Every place where the digit is 0 holds the word IGNORE ({'yes' if r11['ignore_at_zero'] else 'no'}), so those words are skipped. The result is:{pre(r11['pi_selection'])}</li>
</ol>
<div class="open">Partly solved. The selection ends "CLUE DI-RAPH", most likely DIGRAPH with a G missing. That and the odd length (127 letters) suggest one word is lost or misplaced. All 26 letters occur, and no pair is a doubled letter. That fits a digraphic cipher (Playfair-like, but with J present) with an unknown key.</div>

<h2 id="ch12">12. Challenge 12</h2>
<p><a href="{purl(12)}">Post</a>, {POSTS[11][1]} UTC. It has two parts: 25,000 characters of spam e-mail text, and a 536-character string of dots and dashes. The post also lists links to Challenges 1–11. Nobody but AutoModerator commented.</p>
<ol>
 <li>Dots and dashes = 0 and 1, read in groups of 8 as ASCII: <code>{E(r12['ascii'])}</code>.</li>
 <li>Read every letter except "CLUE" by its QWERTY keyboard position (Q=A, W=B, …): <code>{E(r12['qwerty_decoded'])}</code>. "Fat Man" was the bomb dropped on Nagasaki.</li>
 <li>Decode the spam text at <a href="https://www.spammimic.com/decodepw.shtml">spammimic.com</a> with the password <b>Nagasaki</b>:{pre(r12['spammimic_out'])}</li>
 <li>Atbash gives readable fragments, split into five numbered parts:{pre(r12['spam_atbash'])}</li>
</ol>
<div class="open">Partly solved. After Atbash, several fragments read as riddles in plain English, some backwards ("…MATCHES WEDDINGS…", "I HAVE NO HAR… YOU WILL BE DEAD", "MY COLOR IS RE(D)"), and each riddle ends with "…LETTER". The rest is interleaved or Vigenère-enciphered under the "secret". I tried ENIGMA (from Challenge 6), SECRET, NAGASAKI and several other keys as Vigenère, Beaufort and variant, forwards and reversed, with and without Atbash. None improved on Atbash alone (quadgram score −12.7). The final ciphertext "OFRBNINCDFBR" and the clue "WVBWUXFYTZ" are not decoded.</div>

<h2 id="viz">13. Visualizers</h2>
<h3>Challenge 6: the Braille triangle and the tap-code spiral</h3>
<div class="row"><button class="btn" id="v6play">play</button><input type="range" id="v6s" min="0" max="117" value="117"><span class="mono" id="v6t"></span></div>
<div class="imgrow" style="grid-template-columns:minmax(0,1fr) minmax(0,1fr)">
 <div class="scroll"><div class="label">section 1: rows 1–13, read up each column</div><table class="grid tri" id="v6tri"></table></div>
 <div class="scroll"><div class="label">section 2: 11 × 11 in rows, read along the spiral</div><table class="grid" id="v6sp"></table></div>
</div>
<pre class="mono" id="v6out"></pre>
<h3>Challenge 10: the three layers of the glyph grid</h3>
<div class="row"><button class="btn on" data-l="wak">Wakandan letter</button><button class="btn" data-l="col">colour trit</button><button class="btn" data-l="bar">overbar bit</button><button class="btn" data-l="code">glyph class</button></div>
<div class="scroll"><table class="grid g10" id="v10"></table></div>
<pre class="mono" id="v10out"></pre>
<h3>Challenge 7: the 9 × 9 QR text by ring</h3>
<div class="scroll"><table class="grid" id="v7"></table></div>

<h2 id="tables">14. Key tables</h2>
<div class="imgrow">
<div><h3>Morse (Ch 1–5, 9, 12)</h3><div class="scroll" style="max-height:340px;overflow:auto"><table>{morse_rows}</table></div></div>
<div><h3>Ternary colour code (Ch 10)</h3><table><tr><th>letter</th><th>base 3</th><th>colours</th></tr>{tern_rows}</table></div>
<div><h3>Tap code (Ch 6), C = K</h3><table class="grid"><tr><td></td><td>1</td><td>2</td><td>3</td><td>4</td><td>5</td></tr>
{''.join(f'<tr><td>{i+1}</td>' + ''.join(f'<td>{ch}</td>' for ch in row) + '</tr>' for i, row in enumerate(['ABCDE','FGHIJ','LMNOP','QRSTU','VWXYZ']))}</table>
<p class="small">A group of "..  ..." = row 2, column 3 = H.</p></div>
</div>
<h3>QWERTY position and Atbash (Ch 4 paragraph 2, Ch 12)</h3>
<div class="scroll"><table><tr><th>plain</th>{qw_rows}</tr><tr><th>QWERTY</th>{qw_rows2}</tr><tr><th>Atbash</th>{atb_rows}</tr></table></div>
<p class="small">Ch 4 paragraph 2: cipher letter → Atbash → find it in the QWERTY row → the plain letter above. Ch 12: QWERTY row → plain row.</p>
<h3>Braille letters (Ch 6)</h3>
<div class="scroll"><table><tr>{br_rows}</tr></table></div>
<h3>Wakandan glyph classes in Challenge 10</h3>
<p class="small">Each glyph class with an example cell and its letter in the Wakanda Forever chart. Lowercase c and t are the chart's lowercase forms; all the others are uppercase forms.</p>
<div class="scroll"><table><tr><th>example</th><th>class</th><th>letter</th><th class="num">count</th><th>cells</th></tr>{wak_rows}</table></div>
<h3>Digits used as keys</h3>
<p>Ch 4: 2 2 1 1 1 9 6 3 (22-11-1963). Ch 5, Ch 11: π = 3.14159 26535 89793 23846 26433 83279 50288 41971 … Ch 10: Graham's number ends …{E(__import__('graham').graham_tail(40))}.</p>

<h2 id="tool">15. Encoder / decoder</h2>
<div class="card">
 <div class="row"><select id="tm">
  <option value="morse">Morse, nested n times (Ch 1–2)</option>
  <option value="ii">i / і look-alike binary (Ch 5)</option>
  <option value="semi">; / ; look-alike Morse (Ch 3)</option>
  <option value="digits">shift by digit key, e.g. 22111963 or π (Ch 4–5)</option>
  <option value="atq">Atbash + QWERTY position (Ch 4 paragraph 2)</option>
  <option value="qw">QWERTY position (Ch 12)</option>
  <option value="tap">tap code (Ch 6)</option>
  <option value="tern">RGB ternary letters (Ch 10)</option>
  <option value="term">hide text at termial positions (Ch 8)</option>
  <option value="pi">π word selection (Ch 11)</option>
 </select>
 <label>key / n <input type="text" id="tk" value="3" size="14"></label>
 <button class="btn" id="tenc">encode →</button><button class="btn" id="tdec">← decode</button></div>
 <textarea id="ta">HELLO WORLD</textarea>
 <textarea id="tb"></textarea>
 <p class="small" id="thelp"></p>
</div>

<h2 id="how">16. How it was found, dead ends</h2>
<ul>
 <li><b>Comments.</b> PullPush refused automated access ("does not provide free scraping resources for agents"), and Arctic Shift returned errors 1033/530. Thread comments were therefore read from Wayback Machine snapshots: 55 pages from CDX, both new-Reddit JSON and old-Reddit HTML. Seven snapshot fetches returned only Wayback stub pages and were discarded.</li>
 <li><b>Ch 2.</b> The Morse block mixes nesting depths. Decoding everything at the same depth produces '#' garbage. Decoding only the tokens that are still pure dots and dashes converges in 3 passes.</li>
 <li><b>Ch 4.</b> The first substitution solver made paragraph 2 readable, but no single keyed alphabet explained it. Testing combinations of Atbash, ROT13, QWERTY and Caesar shifts on the 19 known letter pairs found exactly one fit with 19/19: Atbash then QWERTY.</li>
 <li><b>Ch 6.</b> Rail fence (2–14 rails) and triangle readings were tried on section 1. Rows-then-columns-bottom-up scored −10.4 (English ≈ −10, random ≈ −13.5). For section 2, plain spirals over 11 × 11, 9 × 13 and other grids peaked at −10.64 with the text nearly in order. Hill-climbing the four empty cells reached −10.00. An exhaustive search over pairs of empty cells then found the exact 117/117 reading. Section 3: 2-D diagonals of every rectangle shape failed; the cube shape worked on the first try.</li>
 <li><b>Ch 7.</b> The QR was rebuilt from dot centroids. Big dots only and small dots only are not valid QR codes. ASCII shifts of all reading orders and leetspeak gave nothing.</li>
 <li><b>Ch 8.</b> 486 keys × 3 modes. The best result was 0.51 printable, and English text would be 1.0.</li>
 <li><b>Ch 10.</b> At first the glyphs were matched against Old South Arabian, then solved as a general substitution (failed). Reading the overbars in groups of 8 (codewarrior0's idea) gave "001A-222Z", and the colours then fell out at once. Wakandan + Caesar over 40 reading orders scored −13.2 at best. Wakandan + Graham digits was tried at every offset of the last 400 digits, and Vigenère with WAKANDA, GRAHAM, TCHALLA and VIBRANIUM. Both scored about −13.2.</li>
 <li><b>Ch 11.</b> Treating 0 as the 10th letter left gaps; every 0 lands on the word IGNORE, so 0 means skip.</li>
 <li><b>Ch 12.</b> The spammimic site has three decoders: plain, "spam with a password" and "fake PGP". Only the password decoder, with "Nagasaki", gave text. Vigenère/Beaufort with ENIGMA, SECRET, NAGASAKI and related keys never beat Atbash alone (−12.7).</li>
</ul>

<h2 id="sources">17. Sources and credits</h2>
<ul>
 <li>Posts by {U('Tribunal95')}: {', '.join(f'<a href="{purl(n)}">Challenge {n}</a> ({POSTS[n-1][1][:10]})' for n in range(1,13))}.</li>
 <li>Solvers and commenters, with comment links above: {U('Aroktyoe')}, {U('arashisenko')}, {U('Seppukki')}, {U('fbastage')}, {U('Talvux')}, {U('opfromthestart')}, {U('theDeliciouspatch')}, {U('Mindraker')}, {U('Puzzleheaded_Cup_571')}, {U('LiaVl')}, {U('notsureifchosen')}, {U('codewarrior0')}, {U('YefimShifrin')}, {U('EZice')}, {U('FrigopieYT')}, {U('PotatoKingTheVII')}.</li>
 <li>Post records: <a href="https://api.pullpush.io/">PullPush</a> (<code>src/pullpush/sub_*.json</code>, fetched before its block on agents). Comments: Wayback Machine snapshots (<code>src/wayback/snap/</code>, index in <code>src/wayback/cdx_*.txt</code>). An example is <a href="https://web.archive.org/web/20221127052129/https://www.reddit.com/r/codes/comments/q9z3ij/challenge_1/">web.archive.org/web/20221127052129/…/q9z3ij/challenge_1/</a>; Challenge 10 is from the 2022-09-16 old-Reddit snapshot.</li>
 <li>Images: Reddit i.redd.it / preview.redd.it, <code>src/reddit_images/</code>. Challenge 11 paste: <a href="https://pastebin.com/raw/VT1fr5aV">pastebin.com/raw/VT1fr5aV</a>. Spammimic decoders: <a href="https://www.spammimic.com/">spammimic.com</a> (responses in <code>src/spammimic/</code>).</li>
 <li>Wakandan alphabet: <a href="https://www.omniglot.com/conscripts/wakandan.htm">Omniglot, Wakandan</a>; <a href="https://www.dcode.fr/wakanda-alphabet">dCode, Wakanda alphabet</a> (glyph images in <code>src/dcode_wakanda/</code>).</li>
 <li>Magnus the Good: <a href="https://en.wikipedia.org/wiki/Magnus_the_Good">Wikipedia</a>; coin engraving from <a href="https://commons.wikimedia.org/wiki/File:Magnus_den_gode_mynt_p.jpg">Wikimedia Commons</a>.</li>
 <li>Code: <code>work/solve_all.py</code> (every layer), <code>work/build_report.py</code> (this page), and per-challenge scripts <code>work/ch*.py</code>. Helpers: <code>morse.py</code>, <code>braille.py</code>, <code>routes.py</code>/<code>spiral.py</code>, <code>graham.py</code>, <code>blowfish.py</code> (checked against Schneier's test vectors), <code>ch08_keys.py</code>, <code>parse_newreddit.py</code>, <code>parse_oldreddit.py</code>.</li>
</ul>

<h2 id="open">18. Open questions</h2>
<ul>
 <li>Ch 2: which calendar, and so which birth year, did the OP intend (1326, 2318, 1426 or 1538)?</li>
 <li>Ch 4: what do "Vsgc - ka, xb, vc, md, ce, nf" mean, and is "cross" the intended coin symbol?</li>
 <li>Ch 6: does the riddle have a fixed answer (e.g. a number of slices), and is "ENIGMA" the secret for Challenge 12?</li>
 <li>Ch 7: how to read the 9 × 9 ring words (n,:EC/R …), and what "COUNT" (version 1) or "GRID" (version 3) refers to.</li>
 <li>Ch 8: the Blowfish key and mode ("S Key").</li>
 <li>Ch 9: the three "phases" and the 744-token Aztec body.</li>
 <li>Ch 10: the right transliteration or shift rule for the glyph layer.</li>
 <li>Ch 11: the digraph key, and the missing letter or word.</li>
 <li>Ch 12: the five riddles, their answers, and the final 12-letter ciphertext.</li>
</ul>
</main>
<script>
const D = {json.dumps(DATA, ensure_ascii=False)};
const $ = id => document.getElementById(id);
// ---- Ch6 visualizer ----
(function(){{
  const tri = D.tri, ord = D.triOrder, sp = D.spGrid, path = D.spPath;
  const triT = $('v6tri'), spT = $('v6sp');
  let k = 0, rowsHtml = '';
  for (let r = 0; r < 13; r++) {{ rowsHtml += '<tr>'; for (let c = 0; c < 13; c++) {{
      if (c <= r) {{ rowsHtml += `<td class="cellc" id="t${{k}}">${{tri[k]}}</td>`; k++; }} else rowsHtml += '<td></td>'; }}
    rowsHtml += '</tr>'; }}
  triT.innerHTML = rowsHtml;
  let h = '';
  for (let r = 0; r < 11; r++) {{ h += '<tr>'; for (let c = 0; c < 11; c++) {{
      const ch = sp[r][c]; h += `<td id="s${{r}}_${{c}}" class="${{ch ? '' : 'blank'}}">${{ch}}</td>`; }} h += '</tr>'; }}
  spT.innerHTML = h;
  const sl = $('v6s');
  function draw() {{
    const n = +sl.value; let o1 = '', o2 = '';
    ord.forEach((ix, i) => {{ const e = $('t' + ix); const f = Math.round(n * 91 / 117);
      e.className = 'cellc' + (i < f ? ' done' : '') + (i === f - 1 ? ' cur' : ''); if (i < f) o1 += tri[ix]; }});
    path.forEach(([r, c], i) => {{ const e = $(`s${{r}}_${{c}}`); e.className = (i < n ? 'done' : '') + (i === n - 1 ? ' cur' : ''); if (i < n) o2 += sp[r][c]; }});
    $('v6t').textContent = n + ' / 117'; $('v6out').textContent = o1 + '\\n' + o2;
  }}
  sl.oninput = draw; draw();
  let timer = null;
  $('v6play').onclick = () => {{ if (timer) {{ clearInterval(timer); timer = null; return; }} sl.value = 0;
    timer = setInterval(() => {{ sl.value = +sl.value + 1; draw(); if (+sl.value >= 117) {{ clearInterval(timer); timer = null; }} }}, 60); }};
}})();
// ---- Ch10 visualizer ----
(function(){{
  const T = $('v10'); let h = '';
  for (let r = 0; r < 9; r++) {{ h += '<tr>'; for (let c = 0; c < 9; c++) h += `<td><img src="img/ch10_cells/r${{r+1}}c${{c+1}}.jpg" alt=""><span id="g${{r*9+c}}"></span></td>`; h += '</tr>'; }}
  T.innerHTML = h;
  function show(layer) {{
    let out = '';
    D.ch10.forEach(([g, col, bar], i) => {{
      const v = layer === 'wak' ? D.wak[g] : layer === 'col' ? ({{R:0,G:1,B:2}})[col] : layer === 'bar' ? bar : g;
      $('g' + i).textContent = v; out += v; }});
    if (layer === 'col') {{ let s = ''; for (let i = 0; i < 81; i += 3) {{ const v = +out[i]*9 + +out[i+1]*3 + +out[i+2]; s += v ? String.fromCharCode(64+v) : ' '; }} out += '\\n→ ' + s; }}
    if (layer === 'bar') {{ let s = ''; for (let i = 0; i + 8 <= 81; i += 8) s += String.fromCharCode(parseInt(out.slice(i, i+8), 2)); out += '\\n→ ' + s.replace(/\\0/g, ''); }}
    $('v10out').textContent = out;
    document.querySelectorAll('[data-l]').forEach(b => b.classList.toggle('on', b.dataset.l === layer));
  }}
  document.querySelectorAll('[data-l]').forEach(b => b.onclick = () => show(b.dataset.l));
  show('wak');
}})();
// ---- Ch7 rings ----
(function(){{
  let h = '';
  for (let r = 0; r < 9; r++) {{ h += '<tr>'; for (let c = 0; c < 9; c++) {{
      const ring = Math.min(r, c, 8 - r, 8 - c); h += `<td class="ring${{ring}}">${{D.ch7[r][c]}}</td>`; }} h += '</tr>'; }}
  $('v7').innerHTML = h;
}})();
// ---- encoder / decoder ----
(function(){{
  const M = D.morse, INV = {{}}; for (const k in M) INV[M[k]] = k;
  const A = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', Q = 'QWERTYUIOPASDFGHJKLZXCVBNM';
  const PI = '31415926535897932384626433832795028841971693993751058209749445923078164062862089986280348253421170679821480865132823066470938446095505822317253594081284811174502841027019385211055596446229489549303819644288109756659334461284756482337867831652712019091456485669234603486104543266482133936072602491412737245870066063155881748815209209628292540917153643678925903600113305305488204665213841469519415116094330572703657595919530921861173819326117931051185480744623799627495673518857527248912279381830119491';
  const menc = s => s.toUpperCase().split(' ').map(w => [...w].map(c => INV[c] || '').filter(x => x).join(' ')).join(' / ');
  const mdec = s => s.trim().split(' / ').map(w => w.split(/\\s+/).map(t => M[t] || (t ? '#' : '')).join('')).join(' ');
  const mapL = (s, f) => [...s].map(ch => {{ const u = ch.toUpperCase(); const i = A.indexOf(u); if (i < 0) return ch; const o = f(u, i); return ch === u ? o : o.toLowerCase(); }}).join('');
  const shiftDigits = (s, key, sign) => {{ let j = 0; return mapL(s, (u, i) => A[(i + sign * +key[(j++) % key.length] + 260) % 26]); }};
  const bits = s => [...new TextEncoder().encode(s)].map(b => b.toString(2).padStart(8, '0')).join('');
  const unbits = b => {{ const a = []; for (let i = 0; i + 8 <= b.length; i += 8) a.push(parseInt(b.slice(i, i + 8), 2)); return new TextDecoder().decode(new Uint8Array(a)); }};
  const TAP = ['ABCDE','FGHIJ','LMNOP','QRSTU','VWXYZ'];
  const tri = n => {{ const s = new Set(); for (let k = 1; k * (k + 1) / 2 <= n; k++) s.add(k * (k + 1) / 2); return s; }};
  const T = {{
   morse: {{h:'key = nesting depth n. Decoding stops when a layer is no longer pure Morse.',
     e:(s,k)=>{{ let x = s; for (let i = 0; i < (+k||1); i++) x = menc(x); return x; }},
     d:(s,k)=>{{ let x = s; for (let i = 0; i < 10; i++) {{ if (/[^.\\-\\/ ]/.test(x)) break; x = mdec(x); }} return x; }} }},
   ii: {{h:'Text → UTF-8 bits; 0 = Latin i, 1 = Cyrillic і (U+0456).',
     e:s=>bits(s).replace(/0/g,'i').replace(/1/g,'\\u0456'), d:s=>unbits([...s].filter(c=>c==='i'||c==='\\u0456').map(c=>c==='i'?'0':'1').join('')) }},
   semi: {{h:'Morse with U+003B ; as dot and U+037E ; (Greek question mark) as dash.',
     e:s=>menc(s).replace(/\\./g,';').replace(/-/g,'\\u037e'), d:s=>mdec(s.replace(/;/g,'.').replace(/\\u037e/g,'-')) }},
   digits: {{h:'key = digit string (e.g. 22111963; "pi" = digits of π). Encode adds, decode subtracts.',
     e:(s,k)=>shiftDigits(s, k==='pi'?PI:k, 1), d:(s,k)=>shiftDigits(s, k==='pi'?PI:k, -1) }},
   atq: {{h:'Decode: Atbash, then QWERTY position (Q→A). Encode is the inverse.',
     e:s=>mapL(s,(u,i)=>A[25-A.indexOf(Q[i])]), d:s=>mapL(s,(u,i)=>A[Q.indexOf(A[25-i])]) }},
   qw: {{h:'Decode: a letter\\'s position on the QWERTY row (Q→A, W→B, …).',
     e:s=>mapL(s,(u,i)=>Q[i]), d:s=>mapL(s,(u,i)=>A[Q.indexOf(u)]) }},
   tap: {{h:'Tap code in the 5×5 square without K (K → C). Groups like ".. ..." = row 2, column 3.',
     e:s=>[...s.toUpperCase().replace(/K/g,'C')].filter(c=>A.includes(c)).map(c=>{{ for (let r=0;r<5;r++){{ const j=TAP[r].indexOf(c); if (j>=0) return '.'.repeat(r+1)+' '+'.'.repeat(j+1); }} }}).join('  '),
     d:s=>s.trim().split(/\\s{{2,}}/).map(g=>{{ const p=g.split(' '); return TAP[p[0].length-1][p[1].length-1]; }}).join('') }},
   tern: {{h:'Each letter = 3 base-3 digits (A=001 … Z=222, space=000), R=0 G=1 B=2.',
     e:s=>[...s.toUpperCase()].map(c=>{{ const v=c===' '?0:A.indexOf(c)+1; return v<0?'':'RGB'[Math.floor(v/9)]+'RGB'[Math.floor(v/3)%3]+'RGB'[v%3]; }}).join(''),
     d:s=>{{ const t=s.toUpperCase().replace(/[^RGB]/g,''); let o=''; for (let i=0;i+3<=t.length;i+=3){{ const v='RGB'.indexOf(t[i])*9+'RGB'.indexOf(t[i+1])*3+'RGB'.indexOf(t[i+2]); o+=v?A[v-1]:' '; }} return o; }} }},
   term: {{h:'Encode: box A = hidden text, key = cover/filler text; hidden letters go to positions 1, 3, 6, 10, … Decode: split box B back into the two.',
     e:(s,k)=>{{ const f=[...k], h=[...s]; let o='', i=1; while (h.length || f.length) {{ if (tri(i).has(i) && h.length) o+=h.shift(); else if (f.length) o+=f.shift(); else o+=h.shift(); i++; }} return o; }},
     d:s=>{{ const t=tri(s.length); let a='', b=''; [...s].forEach((c,i)=>t.has(i+1)?a+=c:b+=c); return a+'\\n---\\n'+b; }} }},
   pi: {{h:'Decode: words separated by spaces or " - "; from word k take letter number (k-th digit of π); digit 0 = skip.',
     e:s=>'(encode not provided)', d:s=>{{ const w=s.trim().split(/\\s+-\\s+|\\s+/); let o=''; w.forEach((x,k)=>{{ const d=+PI[k]; if (d && d<=x.length) o+=x[d-1]; }}); return o; }} }},
  }};
  const sel = $('tm');
  const help = () => $('thelp').textContent = T[sel.value].h;
  sel.onchange = help; help();
  $('tenc').onclick = () => $('tb').value = T[sel.value].e($('ta').value, $('tk').value);
  $('tdec').onclick = () => $('ta').value = T[sel.value].d($('tb').value, $('tk').value);
  $('tenc').click();
}})();
</script>
</body></html>
'''
open(os.path.join(ROOT, 'index.html'), 'w', encoding='utf-8').write(html_out)
print('wrote index.html', len(html_out))
