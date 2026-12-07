#!/usr/bin/env python3
"""Build ../index.html for the Striking_Rhubarb_866 number cipher.

Run from anywhere:  python3 work/build_report.py
Needs work/words10k.txt (top 10k words of Norvig's count_1w.txt) and
work/bigram.json (27x27 letter-bigram log-probs, space = index 0).
"""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "index.html")

CT = "428011122 02 4251027 44272822 8121 3242511115 41181 53118602114160246231122"
ORDER = "opqrsthijklmnuvwxyzabcdefg"          # number n -> ORDER[n-1]
NUM = {c: i + 1 for i, c in enumerate(ORDER)}
USED = set("congratulationsyousolvedmycipherhaveacookie")
BLOCKS = [("o", "t"), ("h", "n"), ("u", "z"), ("a", "g")]
BLOCK_OF = {}
for bi, (a, b) in enumerate(BLOCKS):
    for c in range(ord(a), ord(b) + 1):
        BLOCK_OF[chr(c)] = bi

WORDS = [w.strip() for w in open(os.path.join(HERE, "words10k.txt")) if w.strip()]
WSET = set(WORDS)
BIGRAM = json.load(open(os.path.join(HERE, "bigram.json")))


def splits(s):
    if not s:
        yield ()
        return
    for L in (1, 2):
        if L <= len(s) and s[0] != "0" and 1 <= int(s[:L]) <= 26:
            for r in splits(s[L:]):
                yield (int(s[:L]),) + r


def word_of(nums):
    return "".join(ORDER[n - 1] for n in nums)


def esc(s):
    return html.escape(str(s))


# ---------------------------------------------------------------- data
posted = CT.split()
rows = []
for w in posted:
    rev = w[::-1]
    sp = list(splits(rev))
    words = [word_of(x) for x in sp]
    eng = [x for x in words if x in WSET or x in ("cipher",)]
    best = [x for x in sp if word_of(x) in ("cookie", "a", "have", "cipher", "my", "solved", "you",
                                           "congratulations")][0]
    rows.append(dict(posted=w, rev=rev, nsplit=len(sp), nums=best, word=word_of(best),
                     others=sorted(set(eng) - {word_of(best)})))

# ---------------------------------------------------------------- html pieces
def key_strip():
    cells = []
    for n, c in enumerate(ORDER, 1):
        cls = f"b{BLOCK_OF[c]}" + ("" if c in USED else " inf")
        cells.append(f'<div class="kc {cls}" data-l="{c}"><span class="n">{n}</span>'
                     f'<span class="l">{c.upper()}</span></div>')
    return '<div class="kstrip">' + "".join(cells) + "</div>"


def az_table():
    th = "".join(f"<th>{chr(65 + i)}</th>" for i in range(26))
    td = "".join(
        f'<td class="b{BLOCK_OF[chr(97 + i)]}{"" if chr(97 + i) in USED else " inf"}">'
        f"{NUM[chr(97 + i)]}</td>" for i in range(26))
    return f'<div class="scroll"><table class="az"><tr><th>letter</th>{th}</tr><tr><th>number</th>{td}</tr></table></div>'


def step_table():
    out = ['<table class="steps"><tr><th>#</th><th>posted word</th><th>read right to left</th>'
           '<th>split into numbers</th><th>letters</th><th>splits possible</th><th>other English readings</th></tr>']
    for i, r in enumerate(rows, 1):
        nums = " ".join(str(n) for n in r["nums"])
        others = ", ".join(r["others"]) if r["others"] else "none"
        out.append(f'<tr><td>{i}</td><td class="mono">{r["posted"]}</td><td class="mono">{r["rev"]}</td>'
                   f'<td class="mono">{nums}</td><td class="mono pt"><b>{r["word"].upper()}</b></td>'
                   f'<td>{r["nsplit"]}</td><td class="mono">{esc(others)}</td></tr>')
    out.append("</table>")
    return "\n".join(out)


def reversed_strip():
    """Whole message reversed, words in plaintext order, number over letter."""
    parts = []
    for i, r in enumerate(reversed(rows)):
        cards = "".join(
            f'<div class="nc b{BLOCK_OF[ORDER[n - 1]]}"><span class="n">{n}</span>'
            f'<span class="l">{ORDER[n - 1].upper()}</span></div>' for n in r["nums"])
        parts.append(f'<div class="wgrp"><div class="wlab mono">{r["rev"]}</div><div class="wcards">{cards}</div></div>')
    return '<div class="wrow">' + "".join(parts) + "</div>"


NULL_ROWS = [
    ("forward, numbers 0–25 (lone 0 allowed)", "−2.23", ""),
    ("forward, zero-padded 01 / 02", "−2.18", ""),
    ("letters forward, each number's digits swapped", "−1.94 / −2.14", "base-9 / base-10 number rules"),
    ("each word read right to left", "<b>−1.58 / −1.78</b>", "base-9 / base-10 number rules"),
    ("11 shuffled-digit controls, right to left", "−2.01 … −2.33", "same solver, same settings"),
    ("true key (found afterwards), right to left", "<b>−1.43</b>", "better than anything the annealer reached"),
]


def null_table():
    out = ['<table><tr><th>reading</th><th>best score (nats per letter)</th><th>note</th></tr>']
    for a, b, c in NULL_ROWS:
        out.append(f"<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>")
    out.append("</table>")
    return "\n".join(out)


DIGITS = [("1", 20), ("2", 18), ("4", 8), ("0", 5), ("8", 5), ("5", 4), ("3", 3), ("6", 3), ("7", 2), ("9", 0)]


def digit_bars():
    mx = max(c for _, c in DIGITS)
    out = ['<div class="bars">']
    for d, c in DIGITS:
        out.append(f'<div class="bar"><span class="bl mono">{d}</span><span class="bb" style="width:{c / mx * 100:.0f}%"></span>'
                   f'<span class="bv">{c}</span></div>')
    out.append("</div>")
    return "\n".join(out)


CSS = r"""
:root{--bg:#fafaf8;--fg:#1d1d1b;--muted:#6b6b66;--line:#dcdcd4;--card:#fff;--accent:#0b6e4f;--accent-bg:#e3f3ec;
--warn:#a4400f;--warn-bg:#fbeadf;--b0:#dbe7ff;--b1:#ffe4c7;--b2:#e2f4d6;--b3:#f3dcf2;--hl:#ffd54a;
--mono:Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace}
@media (prefers-color-scheme:dark){:root{--bg:#17181a;--fg:#e8e8e3;--muted:#9a9a92;--line:#333537;--card:#1f2022;
--accent:#5fd1a2;--accent-bg:#173326;--warn:#f0a070;--warn-bg:#3a2416;--b0:#22355a;--b1:#553816;--b2:#24401c;--b3:#4a2449;--hl:#8a6d00}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1000px;margin:0 auto;padding:32px 20px 80px}
h1{font-size:1.6rem;margin:0 0 4px} h2{font-size:1.15rem;margin:40px 0 8px;padding-top:8px;border-top:1px solid var(--line)}
p{margin:8px 0} .sub{color:var(--muted)} a{color:var(--accent)}
.mono,code{font-family:var(--mono);font-size:.92em}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}
.answer{background:var(--accent-bg);border-color:var(--accent)}
.answer .big{font-size:1.45rem;font-weight:700;letter-spacing:.03em}
.label{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}
.ctline{font-family:var(--mono);font-size:1.05rem;word-break:break-all;line-height:1.9}
.note{background:var(--warn-bg);border:1px solid var(--warn);border-radius:8px;padding:10px 14px;font-size:.93rem;margin:12px 0}
table{border-collapse:collapse;width:100%;font-size:.9rem}
th,td{border-bottom:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:top}
th{color:var(--muted);font-weight:600} td.pt{color:var(--accent)}
.scroll{overflow-x:auto}
table.az th,table.az td{text-align:center;padding:4px 3px;font-family:var(--mono);font-size:.85rem;border:1px solid var(--line)}
.b0{background:var(--b0)} .b1{background:var(--b1)} .b2{background:var(--b2)} .b3{background:var(--b3)}
.inf{background-image:repeating-linear-gradient(45deg,transparent 0 5px,rgba(127,127,127,.18) 5px 7px)}
.kstrip{display:grid;grid-template-columns:repeat(13,minmax(0,1fr));gap:4px;margin:10px 0}
.kc{display:flex;flex-direction:column;align-items:center;border:1px solid var(--line);border-radius:6px;padding:3px 0}
.kc .n{font-family:var(--mono);font-size:.72rem;color:var(--muted)} .kc .l{font-weight:700;font-size:1.1rem}
.kc.used{outline:2px solid var(--accent)} .kc.hl{outline:3px solid var(--hl)}
.legend{display:flex;flex-wrap:wrap;gap:6px 14px;font-size:.85rem;color:var(--muted);margin:4px 0}
.legend span.sw{display:inline-block;width:14px;height:14px;border-radius:3px;border:1px solid var(--line);vertical-align:-2px;margin-right:4px}
.wrow{display:flex;flex-wrap:wrap;gap:12px 18px;margin:10px 0}
.wgrp{display:flex;flex-direction:column;gap:3px}
.wlab{font-size:.78rem;color:var(--muted)}
.wcards{display:flex;gap:3px}
.nc{display:flex;flex-direction:column;align-items:center;min-width:30px;padding:3px 4px;border:1px solid var(--line);border-radius:6px}
.nc .n{font-family:var(--mono);font-size:.8rem} .nc .l{font-weight:700;font-size:1.05rem}
.bars{max-width:420px}
.bar{display:flex;align-items:center;gap:8px;margin:2px 0;font-size:.85rem}
.bar .bl{width:1em} .bar .bb{height:12px;background:var(--accent);border-radius:3px;min-width:2px}
ul{margin:6px 0 6px 20px;padding:0} li{margin:4px 0}
/* interactive */
.vz textarea{width:100%;min-height:70px;font-family:var(--mono);font-size:.95rem;padding:8px 10px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg);resize:vertical}
.vz-grid{display:grid;grid-template-columns:1fr 1fr;gap:12px} @media (max-width:720px){.vz-grid{grid-template-columns:1fr}}
.vz label{display:block;font-size:.78rem;letter-spacing:.05em;text-transform:uppercase;color:var(--muted);margin:0 0 3px}
.vz-row{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:8px 0;font-size:.88rem}
.vz input[type=text]{font-family:var(--mono);font-size:.9rem;padding:4px 8px;border:1px solid var(--line);border-radius:6px;background:var(--bg);color:var(--fg);width:22em}
.vz button{padding:3px 10px;font:inherit;font-size:.85rem}
.vz-msg{font-family:var(--mono);font-size:.8rem;color:var(--muted)} .vz-msg.bad{color:#c62828}
.posted{font-family:var(--mono);font-size:1.1rem;line-height:2;word-break:break-all;margin:6px 0}
.posted span.d{padding:1px 1px;border-radius:3px}
.posted span.d.hl{background:var(--hl)}
.vz-words{display:flex;flex-wrap:wrap;gap:14px 20px;margin:10px 0}
.vz-word{border:1px solid var(--line);border-radius:8px;padding:6px 8px;background:var(--card)}
.vz-word .meta{font-size:.72rem;color:var(--muted);margin-bottom:4px}
.vz-word .cards{display:flex;gap:3px}
.vz-card{display:flex;flex-direction:column;align-items:center;min-width:32px;padding:3px 4px;border:1px solid var(--line);border-radius:6px;cursor:default}
.vz-card .raw{font-family:var(--mono);font-size:.68rem;color:var(--muted)}
.vz-card .n{font-family:var(--mono);font-size:.85rem}
.vz-card .l{font-weight:700;font-size:1.1rem;color:var(--accent)}
.vz-card.hl{outline:3px solid var(--hl)}
.vz-card.bad{border-color:#c62828;background:#fde7e4}
.vz-alt{font-size:.75rem;color:var(--muted);margin-top:3px;font-family:var(--mono)}
"""


JS = r"""
const DEFAULT_KEY = "opqrsthijklmnuvwxyzabcdefg";
const BLOCK = {}; [["o","t"],["h","n"],["u","z"],["a","g"]].forEach(([a,b],i)=>{for(let c=a.charCodeAt(0);c<=b.charCodeAt(0);c++)BLOCK[String.fromCharCode(c)]=i;});
const WSET = new Set(WORDS);
const AL = " abcdefghijklmnopqrstuvwxyz";
function bigramScore(w){const q=" "+w+" ";let s=0;for(let i=0;i<q.length-1;i++)s+=BIGRAM[AL.indexOf(q[i])][AL.indexOf(q[i+1])];return s/(w.length+1);}
function wordScore(w){return bigramScore(w)+(WSET.has(w)?3:0);}
const $ = id => document.getElementById(id);
let KEY = DEFAULT_KEY;
function keyOK(k){return k.length===26 && new Set(k).size===26 && /^[a-z]+$/.test(k);}
function num(c){return KEY.indexOf(c)+1;}
function revStr(s){return s.split("").reverse().join("");}

function encode(pt, revWhole){
  const words = pt.toLowerCase().replace(/[^a-z\s]/g,"").split(/\s+/).filter(Boolean);
  const msg = words.map(w=>w.split("").map(num).join("")).join(" ");
  return revWhole ? revStr(msg) : msg;
}
function allSplits(s, cap){
  const out=[]; const cur=[];
  (function rec(i){ if(out.length>=cap)return; if(i===s.length){out.push(cur.slice());return;}
    for(const L of [1,2]){ if(i+L>s.length)continue; const t=s.substr(i,L); if(t[0]==="0")continue; const v=+t; if(v<1||v>26)continue;
      cur.push([i,L,v]); rec(i+L); cur.pop(); } })(0);
  return out;
}
function decode(ct, revWhole){
  // returns list of words; each word = {start, digits, best:[[i,L,v]], alts, n}
  const clean = ct.replace(/[^0-9\s]/g,"").trim().replace(/\s+/g," ");
  const s = revWhole ? revStr(clean) : clean;
  const res=[]; let pos=0;
  for(const w of s.split(" ")){
    if(!w){pos++;continue;}
    const sp = allSplits(w, 20000);
    const scored = sp.map(x=>{const word=x.map(t=>KEY[t[2]-1]).join("");return {x,word,sc:wordScore(word)};}).sort((a,b)=>b.sc-a.sc);
    res.push({start:pos, digits:w, best:scored.length?scored[0].x:null, word:scored.length?scored[0].word:null,
              alts:scored.slice(1,4).map(o=>o.word), n:sp.length});
    pos += w.length+1;
  }
  return {s, len:s.length, words:res, clean};
}
function render(){
  const ctIn = $("vz-ct").value, rw = $("vz-rev").checked;
  const d = decode(ctIn, rw);
  // posted line with digit spans (index in the posted/clean string)
  const posted = $("vz-posted"); posted.innerHTML="";
  for(let i=0;i<d.clean.length;i++){const sp=document.createElement("span");sp.className="d";sp.textContent=d.clean[i];sp.dataset.i=i;posted.appendChild(sp);}
  const box = $("vz-words"); box.innerHTML="";
  const words = rw ? d.words.slice() : d.words;
  const plain=[];
  for(const w of words){
    const div=document.createElement("div"); div.className="vz-word";
    const meta=document.createElement("div"); meta.className="meta";
    meta.textContent = (rw?"read right to left: ":"digits: ")+w.digits+" · "+w.n+" split"+(w.n===1?"":"s");
    div.appendChild(meta);
    const cards=document.createElement("div"); cards.className="cards";
    if(!w.best){const c=document.createElement("div");c.className="vz-card bad";c.innerHTML='<span class="l">?</span><span class="raw">no split</span>';cards.appendChild(c);plain.push("?");}
    else{
      for(const [i,L,v] of w.best){
        const c=document.createElement("div"); const letter=KEY[v-1];
        c.className="vz-card b"+(BLOCK[letter]??0);
        const sIdx=[]; for(let k=0;k<L;k++){const j=w.start+i+k; sIdx.push(rw? d.len-1-j : j);}
        const raw = sIdx.slice().sort((a,b)=>a-b).map(j=>d.clean[j]).join("");
        c.innerHTML='<span class="raw">'+raw+'</span><span class="n">'+v+'</span><span class="l">'+letter.toUpperCase()+'</span>';
        c.dataset.idx=sIdx.join(","); c.dataset.letter=letter;
        c.addEventListener("mouseenter",()=>hl(c,true)); c.addEventListener("mouseleave",()=>hl(c,false));
        cards.appendChild(c);
      }
      plain.push(w.word);
    }
    div.appendChild(cards);
    if(w.alts.length){const a=document.createElement("div");a.className="vz-alt";a.textContent="other splits: "+w.alts.join(", ")+(w.n>4?" …":"");div.appendChild(a);}
    box.appendChild(div);
  }
  $("vz-plainout").textContent = plain.join(" ").toUpperCase();
  markKey(plain.join(""));
}
function hl(card,on){
  card.classList.toggle("hl",on);
  for(const j of card.dataset.idx.split(",")){const sp=document.querySelector('#vz-posted span.d[data-i="'+j+'"]'); if(sp)sp.classList.toggle("hl",on);}
  const kc=document.querySelector('#vz-key .kc[data-l="'+card.dataset.letter+'"]'); if(kc)kc.classList.toggle("hl",on);
}
function buildKeyStrip(){
  const k=$("vz-key"); k.innerHTML="";
  for(let n=1;n<=26;n++){const c=KEY[n-1];const d=document.createElement("div");d.className="kc b"+BLOCK[c];d.dataset.l=c;
    d.innerHTML='<span class="n">'+n+'</span><span class="l">'+c.toUpperCase()+'</span>';k.appendChild(d);}
}
function markKey(text){document.querySelectorAll("#vz-key .kc").forEach(d=>d.classList.toggle("used",text.includes(d.dataset.l)));}
function fromPlain(){ $("vz-ct").value = encode($("vz-pt").value, $("vz-rev").checked); render(); }
function setKey(){
  const v=$("vz-keyin").value.toLowerCase().replace(/[^a-z]/g,"");
  if(keyOK(v)){KEY=v;$("vz-keymsg").textContent="key OK";$("vz-keymsg").className="vz-msg";buildKeyStrip();render();}
  else{$("vz-keymsg").textContent="need all 26 letters once each ("+v.length+" given)";$("vz-keymsg").className="vz-msg bad";}
}
document.addEventListener("DOMContentLoaded",()=>{
  $("vz-keyin").value=DEFAULT_KEY; buildKeyStrip();
  $("vz-ct").addEventListener("input",render);
  $("vz-pt").addEventListener("input",fromPlain);
  $("vz-rev").addEventListener("change",()=>{ if($("vz-pt").value.trim()) fromPlain(); else render(); });
  $("vz-keyin").addEventListener("input",setKey);
  document.querySelectorAll("[data-load-ct]").forEach(b=>b.addEventListener("click",()=>{$("vz-ct").value=b.dataset.loadCt;$("vz-pt").value="";render();}));
  document.querySelectorAll("[data-load-pt]").forEach(b=>b.addEventListener("click",()=>{$("vz-pt").value=b.dataset.loadPt;fromPlain();}));
  $("vz-reset").addEventListener("click",()=>{$("vz-keyin").value=DEFAULT_KEY;setKey();});
  $("vz-ct").value = CT; render();
});
"""


def build():
    words_js = json.dumps(WORDS, separators=(",", ":"))
    bigram_js = json.dumps(BIGRAM, separators=(",", ":"))
    url = "https://www.reddit.com/r/ciphers/comments/1ye69oa/curious_as_to_whether_or_not_anyone_can_solve_my/"
    page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Striking_Rhubarb's number cipher &mdash; solved: CONGRATULATIONS YOU SOLVED MY CIPHER HAVE A COOKIE</title>
<style>{CSS}</style>
</head>
<body>
<main>
<h1>Striking_Rhubarb's number cipher &mdash; solved</h1>
<p class="sub">Eight groups of digits. Read the whole line backwards, cut it into numbers from 1 to 26, and look each number up in a reordered alphabet.</p>
<p class="sub" style="margin-top:-4px">Source: posted by <b>u/Striking_Rhubarb_866</b> on r/ciphers, 6 Dec 2026:
<a href="{url}">&ldquo;Curious as to whether or not anyone can solve my cipher!&rdquo;</a>.
The poster added &ldquo;I'll be here to give hints to any code crackers ;)&rdquo; and &ldquo;(I did invent this myself, by the way)&rdquo;.
This solution used no hints: when I checked the thread archive (6 Dec 2026, about 23:00 UTC), it held only those two lines from the poster.
&middot; <a href="#visualizer">Jump to the interactive decoder</a></p>

<div class="card">
  <div class="label">Ciphertext (as posted)</div>
  <div class="ctline">{CT}</div>
</div>

<div class="card answer">
  <div class="label">Plaintext</div>
  <div class="big">CONGRATULATIONS YOU SOLVED MY CIPHER HAVE A COOKIE</div>
  <p style="margin:6px 0 0">&ldquo;Congratulations, you solved my cipher! Have a cookie.&rdquo; Re-encoding this sentence with the key below gives back all 68 posted digits exactly.</p>
</div>

<p><b>The message read backwards</b>, cut into numbers, with the letter for each number. The small grey line above each word is that word's digits as they read right to left. The colours mark the four alphabet blocks in the key (section 2).</p>
{reversed_strip()}

<h2>1. How the cipher works</h2>
<ol>
  <li><b>Number the alphabet in a custom order.</b> O&nbsp;P&nbsp;Q&nbsp;R&nbsp;S&nbsp;T are 1&ndash;6, H&nbsp;to&nbsp;N are 7&ndash;13, U&nbsp;to&nbsp;Z are 14&ndash;19 and A&nbsp;to&nbsp;G are 20&ndash;26 (full table below).</li>
  <li><b>Write each letter as its number</b>, with no separators inside a word and a space between words. &ldquo;you&rdquo; = Y&nbsp;O&nbsp;U = 18&nbsp;1&nbsp;14 &rarr; <span class="mono">18114</span>.</li>
  <li><b>Reverse the whole message, character by character.</b> The word order flips, and every two-digit number comes out with its digits swapped: <span class="mono">18114</span> becomes <span class="mono">41181</span>, and A = 20 becomes the <span class="mono">02</span> that stands alone as the second &ldquo;word&rdquo;.</li>
</ol>
<p>To decode, undo step 3 (read right to left), then cut each word into numbers from 1 to 26. Most words can be cut more than one way, but in every word only one cut gives a common English word (table in section 3).</p>

<h2>2. The key</h2>
<p>Number &rarr; letter. The 19 letters that appear in the message are plain cells. The seven hatched cells (<b>B F J Q W X Z</b>) never occur. I filled them in from the pattern: every letter that does occur sits in one of four alphabetical runs, and these seven fall in the gaps of those runs.</p>
{key_strip()}
<div class="legend"><span><span class="sw b0"></span>O&ndash;T = 1&ndash;6</span><span><span class="sw b1"></span>H&ndash;N = 7&ndash;13</span><span><span class="sw b2"></span>U&ndash;Z = 14&ndash;19</span><span><span class="sw b3"></span>A&ndash;G = 20&ndash;26</span><span><span class="sw inf"></span>inferred (not in the message)</span></div>
<p>Letter &rarr; number:</p>
{az_table()}
<p style="margin-top:10px">Copyable form: <span class="mono">A20 B21 C22 D23 E24 F25 G26 H7 I8 J9 K10 L11 M12 N13 O1 P2 Q3 R4 S5 T6 U14 V15 W16 X17 Y18 Z19</span></p>
<p>The alphabet is cut into four blocks, A&ndash;G, H&ndash;N, O&ndash;T and U&ndash;Z, and numbered in the order O&ndash;T, H&ndash;N, U&ndash;Z, A&ndash;G. Put another way, it is a Caesar-style numbering that starts at H (H&nbsp;=&nbsp;1 &hellip; G&nbsp;=&nbsp;26) with the H&ndash;N and O&ndash;T blocks swapped. The poster hasn't said how they chose this order.</p>

<h2>3. Word by word</h2>
<p>Posted order. &ldquo;Splits possible&rdquo; counts every way to cut the reversed digits into numbers from 1 to 26. &ldquo;Other English readings&rdquo; lists any other split that is a word in a 10,000-word frequency list.</p>
{step_table()}
<p>Read in plaintext order (last posted word first): <b>CONGRATULATIONS YOU SOLVED MY CIPHER HAVE A COOKIE</b>. The other readings of <span class="mono">8121</span> (OBI, MOI, OPY) are not English in context. MY is the only fit.</p>

<h2>4. How it was found</h2>
<p><b>Digit counts.</b> 1s and 2s make up 38 of the 68 digits, which is how A1Z26-style numbers look (lots of tens digits 1 and 2). There is not a single 9.</p>
{digit_bars()}
<p><b>The zeros give it away.</b> Forward A1Z26 fails at once. A 0 must follow a 1 or 2 (as in 10 or 20), but the ciphertext has <span class="mono">80</span> and <span class="mono">60</span>, plus a word that starts with 0. Word&nbsp;4 also starts <span class="mono">44</span>. That is too big to be one letter's number, so it would have to be a doubled first letter. But every 0 is <i>followed</i> by a 1 or 2: <span class="mono">8<u>01</u></span>, <span class="mono"><u>02</u></span>, <span class="mono">1<u>02</u>7</span>, <span class="mono">6<u>02</u></span>, <span class="mono">6<u>02</u></span>. Read right to left, those are 10 and 20, exactly the A1Z26 rule. The missing 9s fit too: under this key, 9 and 19 are J and Z, and neither occurs in the message.</p>
<p><b>Ruled out first.</b> Before trying the reversal I tested and rejected these (dictionary checks on every word):</p>
<ul>
  <li>A1Z26 with every Caesar shift, every affine map and Atbash, in bases 9 and 10, forward and per-word reversed, with and without zero padding, and with each number's digits reversed;</li>
  <li>all 3,628,800 digit permutations applied to A1Z26;</li>
  <li>a free shift per word (&minus;30 to +89, &times;1/&times;2/&times;3);</li>
  <li>shifts that grow with letter position, running sums, and differences between letters (within words and chained across words);</li>
  <li>keyword Vigen&egrave;re, Beaufort and variant Beaufort with numeric output, using about 29,000 English keywords plus names from the poster's own posts;</li>
  <li>atomic numbers spelling element symbols; indexes into the post title and body (book cipher); each word as one big integer in bases 20&ndash;39; keyboard-, frequency- and Dvorak-ordered alphabets;</li>
  <li>straddling-checkerboard prefix and suffix digits;</li>
  <li>general one-to-one codes of 1&ndash;2 digits read forward. Here word 4 forces either a doubled first letter or codes above 26.</li>
</ul>
<p><b>A solver that picks the split.</b> I wrote a simulated-annealing substitution solver. It scores each word with a 4-gram letter model plus a dictionary bonus, and lets every word pick its own split into numbers. On a planted cipher of the same shape it recovered the plaintext except for three letters that each occur only once. On the real ciphertext, reading each word right to left scored clearly better than reading forward, and better than shuffled-digit controls run through the same pipeline:</p>
{null_table()}
<p>The annealer's best outputs were still not readable (they kept producing &ldquo;&hellip; I LIKE &hellip;&rdquo; and &ldquo;&hellip; SOLVED &hellip;&rdquo;), so the search had found the right direction but not the key.</p>
<p><b>Pattern lock on the long word.</b> Read right to left, word 8 is <span class="mono">22113264206141120681135</span>. It can be cut into numbers from 1 to 26 in 192 ways, and each cut gives a pattern of repeated numbers. Of the 100,000 most common English words, exactly one fits any of those patterns: <b>CONGRATULATIONS</b> = <span class="mono">22 1 13 26 4 20 6 14 11 20 6 8 1 13 5</span>. That fixes 11 letters: O1 R4 S5 T6 I8 L11 N13 U14 A20 C22 G26. Word 2 then reads backwards as 20, the same number as A, so word 2 is &ldquo;A&rdquo;.</p>
<p><b>The rest falls out.</b> Those 11 letters already show the four alphabetical runs: O&nbsp;_&nbsp;_&nbsp;R&nbsp;S&nbsp;T, _&nbsp;I&nbsp;_&nbsp;_&nbsp;L&nbsp;_&nbsp;N, U, A&nbsp;_&nbsp;C&nbsp;_&nbsp;_&nbsp;_&nbsp;G. Filling the runs predicts the whole key, and the remaining six words decode to COOKIE, HAVE, CIPHER, MY, SOLVED and YOU. The new letters cross-check between words: H&nbsp;=&nbsp;7 in both HAVE and CIPHER, E&nbsp;=&nbsp;24 in four words, V&nbsp;=&nbsp;15 in HAVE and SOLVED, and Y&nbsp;=&nbsp;18 in MY and YOU. Encoding the sentence back reproduces the posted ciphertext digit for digit.</p>

<h2>5. Caveats</h2>
<div class="note">
<ul style="margin:0 0 0 18px">
  <li>B, F, J, Q, W, X and Z do not occur, so their numbers (21, 25, 9, 3, 16, 17, 19) are inferred from the run pattern, not observed. If the poster's alphabet breaks the pattern somewhere, only those seven cells could be wrong. The decoded message would not change.</li>
  <li>I can't tell whether the poster wrote the message normally and then reversed it, or wrote it right to left from the start. Both give the same digits.</li>
  <li>The reason for this alphabet order is unknown. The poster hasn't confirmed the solution yet.</li>
</ul>
</div>

<h2 id="visualizer">6. Interactive encoder / decoder</h2>
<p>Type ciphertext to decode it, or plaintext to encode it. Hover a letter card to highlight its digits in the posted line and its cell in the key. The decoder tries every way to cut each word into numbers from 1 to 26 and keeps the most English-looking result: a bonus for words in a built-in list of 10,000 common words, plus a letter-pair model for anything else. The next three cuts are listed under each word.</p>
<div class="card vz">
  <div class="vz-row">
    <span><input type="checkbox" id="vz-rev" checked> <label for="vz-rev" style="display:inline;text-transform:none;letter-spacing:0;font-size:.88rem">reverse the whole message (the posted form)</label></span>
    <span>Load:
      <button type="button" data-load-ct="{CT}">puzzle</button>
      <button type="button" data-load-pt="Congratulations you solved my cipher have a cookie">plaintext</button>
      <button type="button" data-load-pt="The quick brown fox jumps over the lazy dog">pangram</button>
    </span>
  </div>
  <div class="vz-grid">
    <div><label for="vz-pt">Plaintext &rarr; encode</label><textarea id="vz-pt" spellcheck="false" placeholder="type a message"></textarea></div>
    <div><label for="vz-ct">Ciphertext &rarr; decode</label><textarea id="vz-ct" spellcheck="false"></textarea></div>
  </div>
  <div class="vz-row"><span><label for="vz-keyin" style="display:inline">Key (letters for 1&ndash;26)</label> <input type="text" id="vz-keyin" spellcheck="false" autocomplete="off"></span>
    <button type="button" id="vz-reset">reset key</button><span class="vz-msg" id="vz-keymsg"></span></div>
  <div id="vz-key" class="kstrip"></div>
  <div class="label" style="margin-top:12px">Ciphertext digits</div>
  <div id="vz-posted" class="posted"></div>
  <div class="label">Decoded words (in reading order)</div>
  <div id="vz-words" class="vz-words"></div>
  <div class="label">Plaintext</div>
  <div id="vz-plainout" class="mono" style="font-size:1.1rem;font-weight:700"></div>
</div>

<h2>7. Files</h2>
<ul>
  <li><span class="mono">work/build_report.py</span> builds this page. <span class="mono">work/verify.py</span> decodes the ciphertext, re-encodes the plaintext and runs the 100,000-word pattern check on word 8.</li>
  <li><span class="mono">work/sa.py</span> and <span class="mono">work/lm.py</span> are the annealing solver and its 4-gram letter model. The model was trained on an English subtitle sample, which is not included.</li>
</ul>
</main>
<script>
const CT = {json.dumps(CT)};
const WORDS = {words_js};
const BIGRAM = {bigram_js};
{JS}
</script>
</body>
</html>
"""
    with open(OUT, "w") as f:
        f.write(page)
    print("wrote", OUT, len(page), "bytes")


if __name__ == "__main__":
    build()
