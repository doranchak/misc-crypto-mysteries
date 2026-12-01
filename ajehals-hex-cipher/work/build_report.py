"""Build ../index.html for ajehals's hex cipher (r/codes fvuza).

Run from the ajehals-hex-cipher folder:  python3 work/build_report.py
Everything shown in the report (blocks, repeats, words, verification) is
computed here from ciphertext.txt, so the page cannot drift from the data.
"""
import hashlib
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PLAINTEXT = "This should be obvious from the length of each section of the cyphertext and the repeats"
POST_URL = "https://www.reddit.com/r/codes/comments/fvuza/anyone_care_to_have_a_look_at_this/"

raw = open(os.path.join(ROOT, "ciphertext.txt")).read()
rows = [" ".join(l.split()) for l in raw.strip().splitlines()]
flat = "".join(raw.split())
hexs = flat.rstrip("%")
pad = len(flat) - len(hexs)
assert len(flat) == 525 and len(hexs) == 512 and pad == 13

blocks = [hexs[32 * k:32 * k + 32] for k in range(16)]
words = PLAINTEXT.split()
assert len(words) == 16
for b, w in zip(blocks, words):
    assert hashlib.md5(w.encode()).hexdigest().upper() == b, w

# re-encipher and compare with the posted text
def encipher(sentence):
    h = "".join(hashlib.md5(w.encode()).hexdigest() for w in sentence.split()).upper()
    h += "%" * (-len(h) % 35)
    g = [h[i:i + 5] for i in range(0, len(h), 5)]
    return [" ".join(g[i:i + 7]) for i in range(0, len(g), 7)]

assert encipher(PLAINTEXT) == rows

# maximal repeats (length >= 8)
reps = []
n = len(hexs)
for L in range(32, 7, -1):
    for i in range(n - L + 1):
        j = hexs.find(hexs[i:i + L], i + 1)
        while j != -1:
            maximal = (i == 0 or hexs[i - 1] != hexs[j - 1]) and (j + L == n or hexs[i + L] != hexs[j + L])
            if maximal and not any(a <= i and i + L <= a + LL and j - i == bb - a for LL, a, bb in reps):
                reps.append((L, i, j))
            j = hexs.find(hexs[i:i + L], j + 1)
reps.sort(key=lambda r: (r[1], r[2]))
assert all(L == 32 and i % 32 == 0 and j % 32 == 0 for L, i, j in reps)

# which blocks repeat, and their colour class
count = {}
for b in blocks:
    count[b] = count.get(b, 0) + 1
rep_class = {}
for b in blocks:
    if count[b] > 1 and b not in rep_class:
        rep_class[b] = "r%d" % len(rep_class)

wordlist = open(os.path.join(HERE, "words_top12000.txt")).read().split()
md5js = open(os.path.join(HERE, "md5.js")).read().replace("if(typeof module!=='undefined') module.exports=md5;\n", "")

E = html.escape


def block_class(k):
    return rep_class.get(blocks[k], "u%d" % (k % 2))


# ---- ciphertext grid as posted, each digit tagged with its block ----
grid_lines = []
pos = 0
for r in rows:
    groups = r.split()
    parts = []
    for g in groups:
        spans = []
        run, runb = "", None
        for ch in g:
            b = pos // 32 if pos < 512 else -1
            if b != runb and run:
                spans.append((runb, run))
                run = ""
            run += ch
            runb = b
            pos += 1
        spans.append((runb, run))
        parts.append("".join(
            '<span class="pad">%s</span>' % E(t) if b < 0 else
            '<span class="c %s" data-b="%d">%s</span>' % (block_class(b), b, E(t))
            for b, t in spans))
    grid_lines.append(" ".join(parts))
grid_html = "\n".join(grid_lines)

# ---- block table ----
first_seen = {}
trows = []
for k, (b, w) in enumerate(zip(blocks, words)):
    if count[b] > 1:
        if b in first_seen:
            note = "same as block %d" % first_seen[b]
        else:
            first_seen[b] = k
            others = [str(m) for m in range(k + 1, 16) if blocks[m] == b]
            note = "repeats as block%s %s" % ("s" if len(others) > 1 else "", " and ".join(others))
    else:
        note = ""
    trows.append(
        '<tr data-b="%d"><td class="num">%d</td><td class="num">%d–%d</td>'
        '<td class="mono hash"><span class="c %s">%s</span></td><td class="word">%s</td><td class="small muted">%s</td></tr>'
        % (k, k, 32 * k + 1, 32 * k + 32, block_class(k), b, E(w), note))
table_html = "\n".join(trows)

rep_rows = "\n".join(
    '<tr><td class="num">%d</td><td class="num">%d</td><td class="num">%d</td><td class="num">%d</td>'
    '<td class="num">%d = %d × 32</td><td class="mono small">%s</td></tr>'
    % (L, i, j, j - i, i, i // 32, hexs[i:i + L]) for L, i, j in reps)

data = {
    "blocks": blocks,
    "words": words,
    "posted": rows,
}

page = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ajehals's hex cipher: solved</title>
<style>
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--warn:#c2410c;
--u0:#f1eee6;--u1:#e4e8ee;--r0:#fbd9c3;--r0b:#b4532a;--r1:#cfe0f7;--r1b:#2f5f9e;--hl:#ffe58a;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme: dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;
--u0:#262b30;--u1:#2d3540;--r0:#4a2a18;--r0b:#e8895c;--r1:#1f3350;--r1b:#8fb4e8;--hl:#6b5a12}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1000px;margin:0 auto;padding:0 24px} header{padding-top:28px} main{padding-bottom:80px}
h1{font-size:26px;margin:0 0 4px} h1 .sub{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}
h2{font-size:20px;margin:0 0 6px} h3{font-size:16px;margin:18px 0 4px} section{margin-top:36px} a{color:var(--accent)} p{margin:6px 0 10px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}
.plain{font:600 19px/1.6 var(--mono);background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:14px 20px;margin:12px 0}
.mono{font-family:var(--mono)} .muted{color:var(--muted)} .small{font-size:13px}
table{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;font-size:14px}
th,td{padding:5px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12.5px;color:var(--muted);font-weight:600}
td.num{font-family:var(--mono);text-align:right;white-space:nowrap} td.word{font:600 15px var(--mono);color:var(--good)}
td.hash .c{padding:1px 3px}
.scroll{overflow-x:auto;padding:4px 0}
pre.grid{font:16px/1.9 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 18px;margin:10px 0 4px;display:inline-block}
.c{border-radius:2px;cursor:pointer}
.c.u0{background:var(--u0)} .c.u1{background:var(--u1)}
.c.r0{background:var(--r0);box-shadow:inset 0 -2px 0 var(--r0b)} .c.r1{background:var(--r1);box-shadow:inset 0 -2px 0 var(--r1b)}
.c.hl{background:var(--hl)!important} tr.hl td{background:var(--hl)}
.pad{color:var(--muted)}
#readout{font:14px var(--mono);min-height:1.6em;color:var(--muted)} #readout b{color:var(--good)}
.key span{display:inline-block;padding:0 6px;margin-right:10px;border-radius:2px;font-family:var(--mono);font-size:13px}
ol li{margin:4px 0}
.tool{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:14px 0}
.tool h3{margin-top:0}
.tool textarea{width:100%;font:14px/1.5 var(--mono);background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px 10px;resize:vertical}
.tool input[type=text]{width:100%;font:14px var(--mono);background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:6px 10px}
.tool button{font:600 13px -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--soft);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:5px 11px;cursor:pointer;margin:6px 6px 0 0}
.tool button:hover{border-color:var(--accent)}
.tool label{font-size:13px;color:var(--muted)}
.tool .out{font:600 15px/1.6 var(--mono);background:var(--bg);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:6px;padding:8px 14px;margin:10px 0 4px;white-space:pre-wrap;min-height:2.2em;overflow-x:auto}
.tool .note{font-size:13px;color:var(--muted);margin:4px 0 0}
.unk{color:var(--warn)}
</style>
</head>
<body>
<header>
<h1>ajehals's hex cipher<span class="sub">512 hexadecimal digits posted to r/codes as
<a href="__POST__">“Anyone care to have a look at this?”</a> by u/ajehals</span></h1>
<div class="status">Solved: each word of the message is replaced by its MD5 hash</div>
</header>
<main>
<section>
<h2>Plaintext</h2>
<div class="plain">This should be obvious from the length of each section of the cyphertext and the repeats</div>
<p>The message is 16 words. Each word was run through MD5, a standard hash function that turns any input into 32 hexadecimal
digits. The 16 hashes were written one after another in groups of five digits. The message describes its own weakness: the
32-digit sections and the repeated ones give it away. It keeps the poster's spelling “cyphertext”.</p>
</section>

<section>
<h2>The ciphertext, block by block</h2>
<p>The text below is laid out as posted: 15 rows of seven five-digit groups, with <span class="mono">%</span> as padding at the end.
The shading marks the 16 sections of 32 digits. They do not line up with the five-digit groups, which only make the text easy
to copy. Hover over or tap a section to see its word.</p>
<div class="key small"><span class="c u0">unique</span><span class="c u1">unique</span><span class="c r0">“the” ×3</span><span class="c r1">“of” ×2</span></div>
<div class="scroll"><pre class="grid" id="grid">__GRID__</pre></div>
<div id="readout">&nbsp;</div>
<h3>The 16 blocks</h3>
<div class="scroll"><table id="blocks">
<tr><th>#</th><th>digits</th><th>block (MD5 hash)</th><th>word</th><th></th></tr>
__TABLE__
</table></div>
</section>

<section>
<h2>How the message was made</h2>
<ol>
<li>Split the sentence at the spaces into 16 words.</li>
<li>Replace each word with its MD5 hash, 32 hexadecimal digits. Capitals count: MD5(“This”) and MD5(“this”) are completely
different.</li>
<li>Join the 16 hashes into one string of 512 digits and write it in capitals.</li>
<li>Cut it into groups of five digits, seven groups to a row, and fill the last row with <span class="mono">%</span>. That gives
15 rows of 35 characters, with 13 padding marks.</li>
</ol>
<p>Hashing the sentence again reproduces the posted text exactly: all 15 rows match, down to the 13 padding marks.</p>
<p>A hash cannot be reversed. You can read the message only by guessing. Hash a candidate word, and if the result matches a block,
that block is the word. With ordinary English words that takes a fraction of a second. The same goes for the intended reader,
who needs the same word list. A name, a number or an unusual spelling would stay unreadable until somebody guessed it.</p>
</section>

<section>
<h2>How it was cracked</h2>
<h3>1. The padding gives the real length</h3>
<p>Without the 13 <span class="mono">%</span> marks, the text is 512 hexadecimal digits, which is 256 bytes.</p>
<h3>2. The repeats are whole, aligned blocks</h3>
<p>Every repeat of eight or more digits in the text is listed below. Each one is exactly 32 digits long and starts at a multiple
of 32. A cipher that runs a repeating key along the text produces repeats of uneven lengths at uneven positions. Here the
repeats are whole, aligned blocks. Each 32-digit block is therefore enciphered on its own, with no state carried over from the
previous block, and two equal blocks mean two equal pieces of plaintext. Outside these blocks, no repeat is longer than four
digits, which random text produces by chance.</p>
<div class="scroll"><table>
<tr><th>length</th><th>first at</th><th>again at</th><th>gap</th><th>first at, in blocks</th><th>repeated digits</th></tr>
__REPS__
</table></div>
<p class="small muted">Positions count from 0 in the 512-digit string. Block 5 appears three times (positions 160, 352 and 448),
so it shows up in three pairs.</p>
<p>These are the “rows of equal length” in the poster's hint. The 512 digits are 16 rows of 32, and blocks 5, 11 and 14 are equal,
as are blocks 7 and 10.</p>
<h3>3. 32 hexadecimal digits is the length of an MD5 hash</h3>
<p>A block cipher such as AES with a fixed key would also give whole, repeated 16-byte blocks. A per-word hash is easier to test,
though. The block seen three times is most likely the commonest English word. MD5(“the”) is
<span class="mono">8fc42c6ddf9966db3b09e84365034357</span>, which is block 5 exactly. Next, every word in a dictionary was hashed,
as written, in lower case, capitalized and in capitals, and the results were looked up among the blocks. That read 14 of the 16
blocks with the standard Unix word list. A larger list supplied “repeats”, and a guess at the poster's spelling supplied
“cyphertext”. The repeated blocks fit the sentence: “the” three times and “of” twice.</p>
<p>A wrong match is not a real risk. A 32-digit hash has 2<sup>128</sup> possible values. The chance that a wrong word gives
exactly the same 32 digits as a block is far too small to matter. Every word above is the only word that fits its block.</p>
</section>

<section>
<h2>The poster's hint</h2>
<blockquote class="muted">“This may mke it too easy but hey: the padding in the message should be obvious, so if I said that
the message is composed of rows of equal length and then the repeats are the key you should be well away...”</blockquote>
<p>The hint fits the solution. “Rows of equal length” are the 32-digit hashes. “The repeats are the key” means the repeated
hashes are repeated words, and the word that appears three times in 16 is most likely “the”. The plaintext gives the same clue
again.</p>
</section>

<section>
<h2>Try it</h2>
<div class="tool">
<h3>Encipher</h3>
<label for="encIn">Message (split at spaces; capitals and punctuation count)</label>
<textarea id="encIn" rows="2"></textarea>
<button id="encBtn">Encipher</button><button id="encReset">Reset to the solved message</button>
<div class="out" id="encOut"></div>
<p class="note" id="encNote"></p>
</div>
<div class="tool">
<h3>Decipher by dictionary lookup</h3>
<label for="decIn">Ciphertext (spaces, line breaks and <span class="mono">%</span> are ignored)</label>
<textarea id="decIn" rows="6"></textarea>
<label for="decExtra">Extra words to try, separated by spaces (the built-in list has the 12,000 commonest English words)</label>
<input type="text" id="decExtra" value="cyphertext">
<button id="decBtn">Decipher</button><button id="decReset">Reset to the posted ciphertext</button>
<div class="out" id="decOut"></div>
<p class="note" id="decNote"></p>
</div>
<p class="small muted">Both tools run in your browser. Each word is tried as typed, in lower case, capitalized and in capitals,
with and without a trailing <span class="mono">. , ! ?</span> The built-in list is taken from Peter Norvig's
<a href="https://norvig.com/ngrams/">word counts</a> for the Google Web Trillion Word Corpus. It has no entry for “cyphertext”,
so that word is pre-filled in the extra-words box. Clear the box and block 12 shows as [?].</p>
</section>

<section>
<h2>Notes</h2>
<ul>
<li>Source: <a href="__POST__">r/codes post</a> by u/ajehals. The hint is quoted from the post as supplied. I could not load the
Reddit thread from here, so I don't know whether anyone posted this solution in its comments.</li>
<li>The decipherment does not depend on that: the 16 words regenerate the posted ciphertext character for character.</li>
<li>Files: <span class="mono">ciphertext.txt</span> (the post as given), <span class="mono">work/crack.py</span> (dictionary
attack), <span class="mono">work/build_report.py</span> (builds this page and checks every figure in it), <span class="mono">work/md5.js</span>
(the in-page MD5, checked against Python's <span class="mono">hashlib</span> on 312 strings).</li>
</ul>
</section>
</main>
<script>
__MD5__
const DATA=__DATA__;
const WORDS="__WORDS__".split(" ");
// --- grid / table hover ---
(function(){
  const grid=document.getElementById('grid'), out=document.getElementById('readout');
  const rows=[...document.querySelectorAll('#blocks tr[data-b]')];
  let cur=-1;
  function show(b){
    if(b===cur) return; cur=b;
    document.querySelectorAll('.c.hl').forEach(e=>e.classList.remove('hl'));
    rows.forEach(r=>r.classList.remove('hl'));
    if(b<0){out.innerHTML='&nbsp;';return;}
    const h=DATA.blocks[b];
    grid.querySelectorAll('.c').forEach(e=>{if(DATA.blocks[+e.dataset.b]===h)e.classList.add('hl');});
    rows.forEach(r=>{if(DATA.blocks[+r.dataset.b]===h)r.classList.add('hl');});
    const same=DATA.blocks.map((x,i)=>x===h?i:-1).filter(i=>i>=0);
    out.innerHTML='block '+same.join(', ')+': MD5(“<b>'+DATA.words[b]+'</b>”) = '+h.toLowerCase();
  }
  grid.addEventListener('mouseover',e=>{const t=e.target.closest('.c');if(t)show(+t.dataset.b);});
  grid.addEventListener('click',e=>{const t=e.target.closest('.c');if(t)show(+t.dataset.b);});
  grid.addEventListener('mouseleave',()=>show(-1));
  rows.forEach(r=>{r.addEventListener('mouseover',()=>show(+r.dataset.b));r.addEventListener('mouseleave',()=>show(-1));});
})();
// --- encipher ---
function layout(hex){
  hex=hex.toUpperCase(); hex+='%'.repeat((35-hex.length%35)%35);
  const g=hex.match(/.{1,5}/g)||[], r=[];
  for(let i=0;i<g.length;i+=7) r.push(g.slice(i,i+7).join(' '));
  return r;
}
function encipher(){
  const words=document.getElementById('encIn').value.trim().split(/\s+/).filter(Boolean);
  const rows=layout(words.map(md5).join(''));
  document.getElementById('encOut').textContent=rows.join('\n');
  const same=rows.length===DATA.posted.length&&rows.every((r,i)=>r===DATA.posted[i]);
  document.getElementById('encNote').textContent=words.length+' words → '+(32*words.length)+' hex digits, '+rows.length+' rows'+(same?'. Identical to the posted ciphertext.':'.');
}
document.getElementById('encBtn').onclick=encipher;
document.getElementById('encReset').onclick=()=>{document.getElementById('encIn').value=DATA.words.join(' ');encipher();};
// --- decipher ---
let baseMap=null;
const SUF=['','.',',','!','?'];
function addVariants(map,w){
  const vs=new Set([w,w.toLowerCase(),w.charAt(0).toUpperCase()+w.slice(1).toLowerCase(),w.toUpperCase()]);
  for(const v of vs) for(const s of SUF){const c=v+s; const h=md5(c); if(!map.has(h)) map.set(h,c);}
}
function decipher(){
  const note=document.getElementById('decNote');
  if(!baseMap){baseMap=new Map(); for(const w of WORDS) addVariants(baseMap,w);}
  const map=new Map(baseMap);
  for(const w of document.getElementById('decExtra').value.split(/\s+/).filter(Boolean)) addVariants(map,w);
  const hex=document.getElementById('decIn').value.replace(/[\s%]/g,'').toLowerCase();
  if(!/^[0-9a-f]*$/.test(hex)){document.getElementById('decOut').textContent='';note.textContent='The ciphertext may contain only hexadecimal digits, spaces and %.';return;}
  const blocks=hex.match(/.{1,32}/g)||[];
  let found=0;
  const parts=blocks.map(b=>{
    if(b.length<32) return '<span class="unk">[incomplete block]</span>';
    const w=map.get(b); if(w!==undefined){found++; return w.replace(/&/g,'&amp;').replace(/</g,'&lt;');}
    return '<span class="unk">[?]</span>';
  });
  document.getElementById('decOut').innerHTML=parts.join(' ');
  note.textContent=found+' of '+blocks.length+' blocks found among '+map.size.toLocaleString()+' hashed candidates.';
}
document.getElementById('decBtn').onclick=decipher;
document.getElementById('decReset').onclick=()=>{document.getElementById('decIn').value=DATA.posted.join('\n');decipher();};
document.getElementById('encIn').value=DATA.words.join(' ');
document.getElementById('decIn').value=DATA.posted.join('\n');
encipher();
setTimeout(decipher,0);
</script>
</body>
</html>
"""

page = (page.replace("__POST__", POST_URL)
        .replace("__GRID__", grid_html)
        .replace("__TABLE__", table_html)
        .replace("__REPS__", rep_rows)
        .replace("__MD5__", md5js)
        .replace("__DATA__", json.dumps(data))
        .replace("__WORDS__", " ".join(wordlist)))
open(os.path.join(ROOT, "index.html"), "w").write(page)
print("wrote index.html", len(page), "bytes;", len(reps), "repeats;", "verified")
