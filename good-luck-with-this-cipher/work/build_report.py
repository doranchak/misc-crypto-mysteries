"""Build ../index.html for r/Cipher 1yi2qk2 "Good luck with this cipher" (pi-position A1Z26 code).
Inputs: ../results/pi_digits.tsv (API digits + context), ../results/verify_local.txt,
        a base64 BCD file of the first N pi digits (argv[1]) for the in-page encoder."""
import json, os, sys, html
here = os.path.dirname(os.path.abspath(__file__))
root = os.path.dirname(here)
b64 = open(sys.argv[1]).read().strip()
import base64; NEMB = len(base64.b64decode(b64)) * 2  # digits embedded

CT_LINES = ["390990394+9 85663602+7 140412840+7",
            "1785960+7 4403280+5 67145597+7 2151623+5 1815085337+9",
            "218575664+7 167+3 692059604+9 67145597+7 2151623+5 18519828+7",
            # lines 4-5: added by the poster later on 2026-12-11, after the first solve
            "54+1 361+3 1394355096+9 19038+3 270037886+7 41853842+7 460601637+7 580733658+9 248+3 647329984+9 1+3 53239+5 28348749+7 19038+3 131727235+7",
            "85663602+7 2126+3 3227672+7 2889956+7 19038+3 553516+5 145591058+7 18519828+7 19038+3 1815085337+9"]
NEW_FROM = 3   # index of the first added line
dig, ctx = {}, {}
for line in open(os.path.join(root, 'results/pi_digits.tsv')):
    t, r, c = line.rstrip('\n').split('\t')
    dig[t] = json.loads(r)['content']
    ctx[t] = json.loads(c)['content']
verify = open(os.path.join(root, 'results/verify_local.txt')).read()

def letters(s):
    out = []
    for i in range(0, len(s) - 1, 2):
        v = int(s[i:i+2]); out.append(chr(64 + v) if 1 <= v <= 26 else '?')
    return out

# ---------- token table ----------
rows = []
k = 0
words_by_line = []
for li, L in enumerate(CT_LINES):
    tag = ' <span class="newtag">added later</span>' if li >= NEW_FROM else ''
    rows.append(f'<tr class="grp"><td colspan="7">Line {li+1}{tag}</td></tr>')
    wl = []
    for t in L.split():
        k += 1
        x, n = map(int, t.split('+'))
        s = dig[t]; c = ctx[t]
        off = x - max(0, x - 5)          # context window starts 5 digits early, or at the leading 3
        pre, post = c[:off], c[off + len(s):off + len(s) + 5]
        if x - 5 < 0:
            pre = pre[0] + '.' + pre[1:]  # start=0 is the "3" before the decimal point
        lt = letters(s)
        word = ''.join(lt)
        pairs = ' '.join(s[i:i+2] for i in range(0, len(s), 2))
        note = ''
        if t == '167+3':
            word = 'A'
            note = ('<br><span class="warn-t">only the first pair is valid: "93" is not a letter. '
                    '167 is exactly where "01" (= A) first appears in &pi;, so the poster almost '
                    'certainly meant 167+1</span>')
        if t == '1+3':
            note = '<br><span class="warn-t">the first four decimals of &pi;: 3.<b>1415</b>&hellip;</span>'
        wl.append(word)
        strip = (f'<span class="ctx">{pre}</span><span class="win">{s}</span><span class="ctx">{post}</span>')
        rows.append(f'<tr><td>{k}</td><td class="mono">{t}</td><td class="mono">{x:,}</td>'
                    f'<td class="mono">{x+n:,}</td><td class="mono strip">{strip}</td>'
                    f'<td class="mono">{pairs}</td><td class="pt">{word}{note}</td></tr>')
    words_by_line.append(wl)
TOKROWS = '\n'.join(rows)

# ---------- statistics quoted in the text ----------
from collections import Counter
toks = [t for L in CT_LINES for t in L.split()]
NTOK = len(toks)
NDIST = len(dig)
pairs_all = [dig[t][i:i+2] for t in dig for i in range(0, len(dig[t]), 2)]
NPAIRS = len(pairs_all)
NVALID = sum(1 for p in pairs_all if 1 <= int(p) <= 26)
EXP = round(NVALID * 0.5850)      # log10(1/0.26) = 0.585
NS = sorted({int(t.split('+')[1]) for t in toks})
NLIST = ', '.join(map(str, NS[:-1])) + ' or ' + str(NS[-1])
WLENS = ' / '.join(' '.join(str((int(t.split('+')[1]) + 1) // 2) + ('(&rarr;1)' if t == '167+3' else '') for t in L.split())
                   for L in CT_LINES)
NWORDS = len({w for wl in words_by_line for w in wl})
rep_c = Counter(toks)
REPEATS = ', '.join(f'<code>{t}</code> = {"".join(chr(64+int(dig[t][i:i+2])) for i in range(0, len(dig[t]), 2))} &times;{c}'
                    for t, c in sorted(rep_c.items(), key=lambda kv: toks.index(kv[0])) if c > 1)
used = sorted({ch for wl in words_by_line for w in wl for ch in w})
USED = ', '.join(f'{ch}&nbsp;{ord(ch)-64:02d}' for ch in used)
PLAIN_HTML = '<br>'.join(' '.join(wl) for wl in words_by_line[:NEW_FROM]) + \
    '<div class="added"><div class="label" style="margin:6px 0 2px">Lines 4&ndash;5, added later by the poster</div>' + \
    '<br>'.join(' '.join(wl) for wl in words_by_line[NEW_FROM:]) + '</div>'
CT_HTML = '<br><br>'.join(CT_LINES[:NEW_FROM]) + \
    '<div class="added"><div class="label" style="margin:6px 0 2px">Added later by the poster</div>' + \
    '<br><br>'.join(CT_LINES[NEW_FROM:]) + '</div>'
CT_TEXTAREA = '\n'.join(CT_LINES)

# ---------- key table ----------
keycells = ''.join(f'<div class="kc"><span class="n">{i:02d}</span><span class="l">{chr(64+i)}</span></div>'
                   for i in range(1, 27))

POSTDATA = json.dumps({t: dig[t] for t in dig})

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>&ldquo;Good luck with this cipher&rdquo; &mdash; solved: positions in the digits of &pi;</title>
<style>
:root{--bg:#fafaf8;--fg:#1d1d1b;--muted:#6b6b66;--line:#dcdcd4;--card:#fff;--accent:#0b6e4f;--accent-bg:#e3f3ec;
--warn:#a4400f;--warn-bg:#fbeadf;--hl:#ffd54a;--win:#cfe8ff;
--mono:Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#17181a;--fg:#e8e8e3;--muted:#9a9a92;--line:#333537;--card:#1f2022;
--accent:#5fd1a2;--accent-bg:#173326;--warn:#f0a070;--warn-bg:#3a2416;--hl:#8a6d00;--win:#1f3d5c}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1040px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:1.6rem;margin:0 0 4px} h2{font-size:1.15rem;margin:40px 0 8px;padding-top:8px;border-top:1px solid var(--line)}
p{margin:8px 0} .sub{color:var(--muted)} a{color:var(--accent)}
.mono,code{font-family:var(--mono);font-size:.92em}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}
.answer{background:var(--accent-bg);border-color:var(--accent)}
.answer .big{font-size:1.45rem;font-weight:700;letter-spacing:.03em;line-height:1.5}
.label{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
.ctline{font-family:var(--mono);font-size:1.02rem;word-break:break-word;line-height:1.9}
.note{background:var(--warn-bg);border:1px solid var(--warn);border-radius:8px;padding:10px 14px;font-size:.93rem;margin:12px 0}
.warn-t{color:var(--warn);font-size:.8rem;font-weight:400}
table{border-collapse:collapse;width:100%;font-size:.9rem}
th,td{border-bottom:1px solid var(--line);padding:5px 8px;text-align:left;vertical-align:top}
th{color:var(--muted);font-weight:600} td.pt{color:var(--accent);font-weight:700}
td.mono{white-space:nowrap}
.scroll{overflow-x:auto}
.strip .ctx{color:var(--muted)} .strip .win{background:var(--win);border-radius:3px;padding:0 2px;font-weight:700}
.kstrip{display:grid;grid-template-columns:repeat(13,minmax(0,1fr));gap:4px;margin:10px 0}
.kc{display:flex;flex-direction:column;align-items:center;border:1px solid var(--line);border-radius:6px;padding:3px 0;background:var(--card)}
.kc .n{font-family:var(--mono);font-size:.75rem;color:var(--muted)} .kc .l{font-weight:700;font-size:1.1rem}
.flow{display:flex;flex-wrap:wrap;gap:14px;margin:10px 0}
.tok{border:1px solid var(--line);border-radius:8px;background:var(--card);padding:6px 8px;min-width:90px}
.tok .t{font-family:var(--mono);font-size:.8rem;color:var(--muted)}
.tok .d{font-family:var(--mono);font-size:.95rem;letter-spacing:.02em}
.tok .w{font-weight:700;font-size:1.1rem;color:var(--accent)}
textarea,input{font-family:var(--mono);font-size:.95rem;width:100%;padding:8px;border:1px solid var(--line);border-radius:6px;background:var(--card);color:var(--fg)}
button{font:inherit;padding:6px 12px;border-radius:6px;border:1px solid var(--accent);background:var(--accent-bg);color:var(--fg);cursor:pointer;margin:6px 6px 0 0}
.out{font-family:var(--mono);white-space:pre-wrap;word-break:break-word;margin-top:8px}
pre{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:10px 12px;overflow-x:auto;font-size:.82rem}
ul{margin:6px 0 6px 20px;padding:0} li{margin:3px 0}
tr.grp td{background:var(--accent-bg);font-weight:600;font-size:.82rem;letter-spacing:.04em;text-transform:uppercase;color:var(--muted)}
.newtag{display:inline-block;margin-left:6px;padding:0 6px;border:1px solid var(--accent);border-radius:9px;font-size:.7rem;color:var(--accent);text-transform:none;letter-spacing:0}
.added{margin-top:10px;padding-top:6px;border-top:1px dashed var(--accent)}
</style>
</head>
<body>
<main>
<h1>&ldquo;Good luck with this cipher&rdquo;</h1>
<p class="sub">r/Cipher post <a href="https://www.reddit.com/r/Cipher/comments/1yi2qk2/good_luck_with_this_cipher/">1yi2qk2</a> by u/dragondboss, 2026-12-11 &middot; solved 2026-12-11 &middot; updated the same day when the poster added lines 4&ndash;5</p>

<div class="card answer">
<div class="label">Plaintext</div>
<div class="big">__PLAIN__</div>
<p style="margin-top:10px">Each token <code>x+n</code> points into the decimal digits of &pi;. Start at digit number <i>x</i> after the decimal point and read through digit <i>x+n</i>, which gives <i>n</i>+1 digits. Split those digits into pairs and read each pair as a letter: 01&nbsp;=&nbsp;A &hellip; 26&nbsp;=&nbsp;Z. For example, 390990394+9 gives &pi; digits 390,990,394&ndash;390,990,403 = <code>08 05 12 12 15</code> = HELLO. Each position is the first place that digit string appears in &pi;, so the poster probably got the positions from a &ldquo;search &pi;&rdquo; tool.</p>
<p>One token has a slip. <code>167+3</code> reads <code>0193</code>, but 93 is not a letter. Digit 167 is where &ldquo;01&rdquo; (A) first appears in &pi;, so the poster meant <code>167+1</code> = A. Line 4 shows the poster knows the rule, because the one-letter word I is written correctly there as <code>54+1</code>.</p>
</div>

<h2>1. Source</h2>
<p>The post is text only, with no image. The first three lines are the raw selftext from Arctic Shift, which captured the post at 04:33 UTC and again at 18:33 UTC on 2026-12-11. The poster added lines 4 and 5 later that day, so neither archive snapshot has them.</p>
<div class="card ctline">__CTHTML__</div>
<ul>
<li>Original: <a href="https://www.reddit.com/r/Cipher/comments/1yi2qk2/good_luck_with_this_cipher/">r/Cipher 1yi2qk2</a> &ldquo;Good luck with this cipher&rdquo;, u/dragondboss, 2026-12-11 04:33 UTC.</li>
<li>Crossposts by the same user: r/Decoders <a href="https://www.reddit.com/r/Decoders/comments/1yi2sj7/">1yi2sj7</a> (04:36 UTC) and <a href="https://www.reddit.com/r/Decoders/comments/1yipm5w/">1yipm5w</a> &ldquo;Good luck with this!&rdquo; (23:32 UTC), both removed by moderators. Also r/ciphers <a href="https://www.reddit.com/r/ciphers/comments/1yipoov/">1yipoov</a> (23:36 UTC), where the only comment is from AutoModerator.</li>
<li>The only human comment in the thread is from u/GIRASOL-GRU, who guessed that each chunk of numbers might stand for one letter and asked for more ciphertext. The poster&rsquo;s new line 5 answers that request: THIS IS ONLY DONE TO ADD MORE TEXT TO SOLVE. The archived threads contain no solution.</li>
<li>u/dragondboss has no other posts or comments in the archive, so there were no hints to find there.</li>
</ul>

<h2>2. Decryption, token by token</h2>
<p>The &pi; digits come from Google Cloud&rsquo;s public &pi; API (<code>api.pi.delivery/v1/pi?start=x&amp;numberOfDigits=n+1</code>). In that API, <code>start=0</code> is the leading 3, so <code>start=x</code> is the <i>x</i>-th digit after the decimal point. Grey digits are the 5 digits of context on each side, and the blue box is the window the token points to. (For <code>1+3</code> the context starts at the 3 before the decimal point.)</p>
<div class="scroll"><table>
<tr><th>#</th><th>token</th><th>start x</th><th>end x+n</th><th>&pi; digits (context | window | context)</th><th>pairs</th><th>letters</th></tr>
__TOKROWS__
</table></div>

<h3 style="font-size:1rem;margin-top:22px">Full key (two-digit A1Z26)</h3>
<div class="kstrip">__KEYCELLS__</div>
<p class="sub">Letter &rarr; pair is the same table read the other way: A&nbsp;=&nbsp;01, B&nbsp;=&nbsp;02, &hellip;, Z&nbsp;=&nbsp;26. The message uses __USED__.</p>

<h2>3. Why it works: evidence and checks</h2>
<ul>
<li><b>The &ldquo;+n&rdquo; values are always odd.</b> All __NTOK__ tokens have n = __NLIST__. Each letter takes 2 digits, so a word of L letters needs 2L digits, and the end offset is n = 2L&minus;1. This rule explains why no even offset ever appears, and it gives word lengths of __WLENS__, which look like normal English.</li>
<li><b>Every window is valid A1Z26 text.</b> Random digit pairs fall in 01&ndash;26 only 26% of the time. The __NDIST__ distinct windows hold __NPAIRS__ pairs, and __NVALID__ of them are valid letters. The only bad one is the &ldquo;93&rdquo; in the 167+3 slip. That many valid pairs by chance would have odds of about 0.26<sup>__NVALID__</sup> &asymp; 10<sup>&minus;__EXP__</sup>, and on top of that they spell __NWORDS__ distinct English words that make a sensible message.</li>
<li><b>The same word always gets the same token.</b> __REPEATS__. A fixed lookup (the first place the word appears) gives exactly this.</li>
<li><b>The API and a local computation agree.</b> I computed the first 20,000,000 digits of &pi; independently (Chudnovsky series with binary splitting, Python <code>decimal</code>; script <code>work/pi_digits.py</code>). They match the API windows for every token inside that range.</li>
<li><b>The positions are first occurrences.</b> For every token below 20M, the position is the earliest place its digit string appears in &pi;. For the larger positions, the string does not appear anywhere in the first 20M digits, which is consistent. So the poster most likely typed each word&rsquo;s digit string into a &ldquo;search &pi;&rdquo; site and copied the reported position. The short words in lines 4&ndash;5 sit where first occurrences of 2- and 4-digit strings should be: NO is <code>1+3</code> (the 1415 that opens &pi;), I is <code>54+1</code>, IN <code>248+3</code>, AM <code>361+3</code>, IS <code>2126+3</code> and TO <code>19038+3</code>.</li>
<li><b>The 167+3 slip.</b> <code>0193</code> cannot be read as two letters, because 93 is out of range. The string &ldquo;01&rdquo; (A) first appears at digit 167, the same position the poster gave. So the poster looked up &ldquo;01&rdquo; but wrote +3 where +1 was needed. It is a typo, not a misunderstanding of the system: in line 4 the one-letter word I is correctly <code>54+1</code>. SEND A REPLY WITH THE TEXT also confirms A.</li>
</ul>
<pre>__VERIFY__</pre>

<h2>4. Interactive decoder and encoder</h2>
<div class="card">
<div class="label">Decoder: tokens <code>x+n</code> &rarr; &pi; digits &rarr; letters</div>
<textarea id="dec-in" rows="6">__CTTEXT__</textarea>
<button id="dec-go">Decode</button><button id="dec-net" title="queries api.pi.delivery for tokens not available offline">Decode, fetching unknown positions online</button>
<div id="dec-flow" class="flow"></div>
<div id="dec-out" class="out"></div>
<p class="sub">Works offline using the first __NEMB__ digits of &pi; embedded in this page, plus the windows for the post&rsquo;s own tokens. The second button fetches any other position from Google&rsquo;s public &pi; API (api.pi.delivery). That is the only network request this page makes, and only when you click that button.</p>
</div>
<div class="card">
<div class="label">Encoder: text &rarr; first position of each word in &pi; (searched in the embedded __NEMB__ digits)</div>
<input id="enc-in" value="GO PI">
<button id="enc-go">Encode</button>
<div id="enc-out" class="out"></div>
<p class="sub">Words of 1&ndash;2 letters (2&ndash;4 digits) always appear within the embedded digits. A 3-letter word (6 digits) usually first appears around position 10<sup>6</sup>, so it may be missing here. Longer words need a big &pi; search tool, like the one the poster used for positions up to 1.8 billion.</p>
</div>

<h2>5. How it was found</h2>
<ol>
<li>I pulled the post, all comments on the original and its three crossposts, and the poster&rsquo;s history from the Arctic Shift and Pullpush archives. The thread had no hints and no answers.</li>
<li>I tested the obvious arithmetic readings first, and all of them failed: base 2&ndash;99 conversions of <i>x</i>, <i>x</i>+<i>n</i>, <i>x</i>&minus;<i>n</i> and <i>x</i>&middot;<i>n</i> (standard and bijective) with Caesar shifts by <i>n</i> or by position; products of letter values or letter primes (several numbers are prime or have large prime factors); hashes; and sums of powers.</li>
<li>Two features stood out: every offset <i>n</i> is odd, and the size of <i>x</i> grows roughly like 10<sup>n</sup>, which is how far you must look into a random digit sequence before an (n+1)-digit string first appears. That pointed to <i>x</i> being a position in a long run of digits, with the offset marking where the string ends. The obvious long run of digits is &pi;.</li>
<li>Reading &pi; at 390,990,394 gave <code>0805121215</code> = HELLO. Every other token then decoded the same way.</li>
<li>Later that day the poster added lines 4 and 5 (19 new positions, 25 tokens). They decoded the same way with no change to the method. All the new positions below 20M are again first occurrences, and every new pair is a valid letter.</li>
</ol>

<h2>6. Files</h2>
<ul>
<li><code>work/source/</code>: archived JSON of the post, comments, crossposts and author history (Arctic Shift).</li>
<li><code>work/decode_pi.sh</code>: fetches each window (plus context) from api.pi.delivery &rarr; <code>results/pi_digits.tsv</code>.</li>
<li><code>work/decode.py</code>: turns digit pairs into letters &rarr; <code>results/decoded.txt</code>.</li>
<li><code>work/pi_digits.py</code>: local Chudnovsky &pi; digit generator. <code>work/verify_local.py</code>: compares the API with the local digits and runs the first-occurrence test &rarr; <code>results/verify_local.txt</code>.</li>
<li><code>work/bases.py</code>, <code>work/explore.py</code>: the negative base-conversion and factorisation tests.</li>
<li><code>work/build_report.py</code>, <code>work/embed_digits.py</code>: build this page.</li>
</ul>

<h2>7. Credits</h2>
<ul>
<li>Puzzle: u/dragondboss (<a href="https://www.reddit.com/r/Cipher/comments/1yi2qk2/good_luck_with_this_cipher/">r/Cipher 1yi2qk2</a> and crossposts).</li>
<li>Thread comment: u/GIRASOL-GRU (suggested a letter-per-chunk substitution and asked for more ciphertext).</li>
<li>&pi; digits: Google Cloud&rsquo;s <a href="https://pi.delivery/">pi.delivery</a> API (the 100-trillion-digit computation by Emma Haruka Iwao, computed with y-cruncher by Alexander J. Yee). They were cross-checked against a local Chudnovsky computation.</li>
<li>Reddit archive: <a href="https://arctic-shift.photon-reddit.com/">Arctic Shift</a> and <a href="https://pullpush.io/">Pullpush</a>.</li>
<li>Decryption and report: Claude (Anthropic) for doranchak/misc-crypto-mysteries.</li>
</ul>
</main>
<script>
const PIB64="__PIB64__";
const POST=__POSTDATA__;
let PI=null;
function piDigits(){
  if(PI) return PI;
  const bin=atob(PIB64); const a=new Array(bin.length);
  for(let i=0;i<bin.length;i++){const b=bin.charCodeAt(i); a[i]=String.fromCharCode(48+(b>>4))+String.fromCharCode(48+(b&15));}
  PI=a.join(''); return PI;
}
function lettersOf(s){let w='';for(let i=0;i+1<s.length;i+=2){const v=+s.substr(i,2);w+=(v>=1&&v<=26)?String.fromCharCode(64+v):'?';}return w;}
function pairsOf(s){return s.match(/.{1,2}/g).join(' ');}
function localWindow(x,n){
  const k=x+'+'+n; if(POST[k]) return POST[k];
  const p=piDigits(); if(x>=1&&x+n<=p.length) return p.substr(x-1,n+1);
  return null;
}
async function decode(online){
  const txt=document.getElementById('dec-in').value;
  const flow=document.getElementById('dec-flow'); flow.innerHTML='';
  const lines=txt.split(/\n/); const out=[];
  for(const L of lines){
    const ws=[];
    for(const t of L.trim().split(/\s+/).filter(Boolean)){
      const m=t.match(/^(\d+)\+(\d+)$/); let d=null,w='';
      if(!m){ws.push('['+t+'?]');continue;}
      const x=+m[1],n=+m[2];
      d=localWindow(x,n);
      if(d===null&&online){
        try{const r=await fetch('https://api.pi.delivery/v1/pi?start='+x+'&numberOfDigits='+(n+1));const j=await r.json();d=j.content;}catch(e){d=null;}
      }
      if(d===null){w='[not offline]';}
      else{w=lettersOf(d); if(w.length>1&&w.slice(1).replace(/[^?]/g,'')===w.slice(1)&&w[0]!=='?'){w=w[0]+'*';}}
      const box=document.createElement('div'); box.className='tok';
      box.innerHTML='<div class="t">'+t+'</div><div class="d">'+(d?pairsOf(d):'&mdash;')+'</div><div class="w">'+w+'</div>';
      flow.appendChild(box); ws.push(w);
    }
    out.push(ws.join(' '));
  }
  document.getElementById('dec-out').textContent=out.join('\n')+(out.join('').includes('*')?'\n(* = only the leading pair is a valid letter, e.g. 167+3 -> 01|93 -> A)':'');
}
function encode(){
  const p=piDigits(); const words=document.getElementById('enc-in').value.toUpperCase().split(/\s+/).filter(Boolean);
  const res=[];
  for(const w0 of words){
    const w=w0.replace(/[^A-Z]/g,''); if(!w) continue;
    const s=[...w].map(c=>String(c.charCodeAt(0)-64).padStart(2,'0')).join('');
    const i=p.indexOf(s);
    res.push(w.padEnd(10)+' '+s.padEnd(14)+' '+(i>=0?((i+1)+'+'+(s.length-1)):'not in the first '+p.length.toLocaleString()+' digits'));
  }
  document.getElementById('enc-out').textContent=res.join('\n');
}
document.getElementById('dec-go').onclick=()=>decode(false);
document.getElementById('dec-net').onclick=()=>decode(true);
document.getElementById('enc-go').onclick=encode;
decode(false); encode();
</script>
</body>
</html>
"""
out = (HTML.replace('__TOKROWS__', TOKROWS).replace('__KEYCELLS__', keycells)
       .replace('__VERIFY__', html.escape(verify.strip())).replace('__NEMB__', f'{NEMB:,}')
       .replace('__POSTDATA__', POSTDATA).replace('__PLAIN__', PLAIN_HTML).replace('__CTHTML__', CT_HTML)
       .replace('__CTTEXT__', CT_TEXTAREA).replace('__USED__', USED).replace('__NTOK__', str(NTOK))
       .replace('__NLIST__', NLIST).replace('__WLENS__', WLENS).replace('__NDIST__', str(NDIST))
       .replace('__NPAIRS__', str(NPAIRS)).replace('__NVALID__', str(NVALID)).replace('__EXP__', str(EXP))
       .replace('__NWORDS__', str(NWORDS)).replace('__REPEATS__', REPEATS)
       .replace('__PIB64__', b64))
open(os.path.join(root, 'index.html'), 'w').write(out)
print('wrote index.html', len(out), 'bytes; embedded digits', NEMB)
