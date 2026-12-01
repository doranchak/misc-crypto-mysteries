"""Build ../index.html for the 4chan /b/ "MANTA169" substitution cipher.

Run from anywhere:  python3 build_report.py
Every figure quoted in the page is computed and checked here.
"""
import base64
import html
import os
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "index.html")

PLAIN_AB = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
CIPHER_AB = "MABCDEFGHIJKLNOPQRSTUVWXYZ"   # M moved to the front
ENC = str.maketrans(PLAIN_AB, CIPHER_AB)
DEC = str.maketrans(CIPHER_AB, PLAIN_AB)

ct = open(os.path.join(HERE, "ciphertext.txt")).read().rstrip("\n")
UNENCIPHERED = "Guide You"
assert ct.count(UNENCIPHERED) == 1

# decrypt everything except the two words the poster left in clear
before, after = ct.split(UNENCIPHERED)
pt = before.translate(DEC) + UNENCIPHERED + after.translate(DEC)

EXPECTED = """HELLO TO THE PEOPLE OF 4CHAN, A GROUP OF UNNAMED INDIVIDUALS HAVE LAUNCHED A RECRUITMENT PROGRAM KNOWN AS MANTA169
THESE UNNAMED INDIVIDUALS ARE LOOKING FOR HIGHLY INTELLIGENT INDIVIDUALS SKILLED IN CRYPTOGRAPHY, CYBER SECURITY, SOCIAL ENGINEERING, WEAPON MANUFACTURING, AND OTHER FIELDS.
IF YOU ARE INTERESTED PLEASE LEAVE YOUR EMAIL BELOW WITH A M TWO SPACES BEFORE IT.

MAY THE MANTIS Guide You
MANTA169"""
assert pt == EXPECTED, pt

# re-enciphering the plaintext reproduces the post exactly
b2, a2 = pt.split(UNENCIPHERED)
assert b2.translate(ENC) + UNENCIPHERED + a2.translate(ENC) == ct

# enciphered, "Guide You" would have been "FUHCD YOU"
assert UNENCIPHERED.upper().translate(ENC) == "FUHCD YOU"

body = before + after
letters = [c for c in body if c.isupper()]
N_LETTERS = len(letters)
assert N_LETTERS == 322
plain_used = sorted(set(c for c in body.translate(DEC) if c.isupper()))
unused = [c for c in PLAIN_AB if c not in plain_used]
assert unused == list("JQXZ")
fixed_seen = [c for c in plain_used if CIPHER_AB[PLAIN_AB.index(c)] == c]
assert "".join(fixed_seen) == "NOPRSTUVWY"
moved_seen = [c for c in plain_used if c not in fixed_seen]
assert "".join(moved_seen) == "ABCDEFGHIKLM"

# the 4chan reply's solution (screenshot, post No.801560361), lower case, no punctuation
reply = ("hello to the people of chan a group of unnamed individuals have launched a recruitment "
         "program known as manta these unnamed individuals are looking for highly intelligent "
         "individuals skilled in cryptography cyber security social engineering weapon manufacturing "
         "and other fields if you are interested please leave your email below with a m two spaces "
         "before it may the mantis manta")
ours = "".join(c for c in pt.lower() if c.isalpha() or c.isspace())
ours = " ".join(ours.split())
# the reply drops the digits and the words "guide you"
assert ours.replace("guide you ", "") == reply, ours

# --- the Reddit comment ---------------------------------------------------
COMMENT = ("TXg3TTUzbjNxaUptcEQyWjJLd3RqT3JQTnczOGtOdm9YejkvL3hleWY2UWdaTXBhOHU0"
           "RUUyL1ZmZS83aVN1MUdwZG1qZG1RNTc4PQo=")
layer1 = base64.b64decode(COMMENT)
assert layer1.endswith(b"=\n")
inner = layer1.decode().strip()
assert inner == "Mx7M53n3qiJmpD2Z2KwtjOrPNw38kNvoXz9//xeyf6QgZMpa8u4EE2/Vfe/7iSu1GpdmjdmQ578="
core = base64.b64decode(inner)
assert len(core) == 56
assert not core.startswith(b"Salted__")
n_high = sum(b >= 0x80 for b in core)
n_print = sum(0x20 <= b < 0x7F for b in core)
hexrows = [core[i:i + 16].hex(" ") for i in range(0, 56, 16)]


def esc(s):
    return html.escape(s, quote=False)


def key_table():
    top = "".join(f"<td>{c.lower()}</td>" for c in PLAIN_AB)
    bot = "".join(
        f'<td class="{"mv" if p != c else "fx"}">{c}</td>' for p, c in zip(PLAIN_AB, CIPHER_AB))
    return (f'<table class="key"><tr><th>plain</th>{top}</tr>'
            f'<tr><th>cipher</th>{bot}</tr></table>')


def interlinear():
    rows = []
    for cl, pl in zip(ct.split("\n"), pt.split("\n")):
        if not cl:
            continue
        rows.append(f'<div class="il"><div class="c">{esc(cl)}</div><div class="p">{esc(pl)}</div></div>')
    return "\n".join(rows)


CSS = """
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--warn:#c2410c;--warn-soft:#fde7d9;--mono:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace}
@media (prefers-color-scheme: dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;--warn-soft:#3a2516}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1060px;margin:0 auto;padding:0 24px} header{padding-top:28px} main{padding-bottom:80px}
h1{font-size:26px;margin:0 0 4px} h1 .sub{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}
h2{font-size:20px;margin:0 0 6px} h3{font-size:16px;margin:18px 0 4px} section{margin-top:36px} a{color:var(--accent)} p{margin:6px 0 10px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}
.status.open{background:var(--warn-soft);color:var(--warn);border-color:var(--warn)}
.plain{font:600 16px/1.6 var(--mono);background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:14px 20px;margin:12px 0;white-space:pre-wrap}
.mono{font-family:var(--mono)} .muted{color:var(--muted)} .small{font-size:13px}
figure.photo{margin:10px 0} figure.photo img{max-width:100%;border:1px solid var(--line);border-radius:8px;background:#fff} figure.photo figcaption{font-size:13px;color:var(--muted)}
.scroll{overflow-x:auto;padding:4px 0}
table.key{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);font:600 15px var(--mono)}
table.key td,table.key th{border:1px solid var(--line);padding:4px 7px;text-align:center}
table.key th{background:var(--soft);font:600 12px -apple-system,BlinkMacSystemFont,sans-serif;color:var(--muted)}
table.key td.mv{background:var(--good-soft);color:var(--good)} table.key td.fx{color:var(--muted)}
.il{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 14px;margin:8px 0;font:14px/1.5 var(--mono)}
.il .c{color:var(--muted)} .il .p{color:var(--good);font-weight:600}
ul{margin:6px 0 10px;padding-left:22px} li{margin:3px 0}
pre.blob{font:13px/1.5 var(--mono);background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:10px 14px;overflow-x:auto;white-space:pre-wrap;word-break:break-all}
.tool{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:14px 0}
.tool h3{margin-top:0}
.tool textarea{width:100%;font:15px/1.5 var(--mono);background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px 10px;resize:vertical}
.tool button{font:600 13px -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--soft);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:5px 11px;cursor:pointer;margin:6px 6px 0 0}
.tool button:hover{border-color:var(--accent)}
.tool .out{font:600 15px/1.6 var(--mono);background:var(--bg);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:6px;padding:8px 14px;margin:10px 0 4px;white-space:pre-wrap;min-height:2.2em}
"""

JS = f"""
const P = "{PLAIN_AB}", C = "{CIPHER_AB}";
function map(s, from, to) {{
  return s.toUpperCase().split("").map(ch => {{ const i = from.indexOf(ch); return i < 0 ? ch : to[i]; }}).join("");
}}
const box = document.getElementById("toolIn"), out = document.getElementById("toolOut");
document.getElementById("btnDec").onclick = () => out.textContent = map(box.value, C, P);
document.getElementById("btnEnc").onclick = () => out.textContent = map(box.value, P, C);
out.textContent = map(box.value, C, P);
"""

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>4chan /b/ “MANTA169” cipher: solved</title>
<style>{CSS}</style>
</head>
<body>
<header>
<h1>4chan /b/ “MANTA169” cipher<span class="sub">A screenshot of a 4chan /b/ thread (6 June 2019), posted to r/codes as
<a href="https://www.reddit.com/r/codes/comments/bxkbv2/from_4chanb_what_else_can_i_say/">“From 4chan/b/, what else can I say”</a>
by u/Mindraker</span></h1>
<div class="status">Solved: a simple substitution, the alphabet with M moved to the front</div>
</header>
<main>

<section>
<h2>Plaintext</h2>
<div class="plain">{esc(pt)}</div>
<p>The message is a recruitment call from an anonymous “MANTA169” group. One reply on the board said it looked like a Cicada 3301 imitation.
The words “Guide You” were left unenciphered; everything else, apart from the digits and punctuation, was enciphered.</p>
<figure class="photo"><img src="4chan-screenshot.png" alt="4chan thread: an all-capitals cipher post with a mantis picture, a reply giving the decryption, and a second reply">
<figcaption>The screenshot from the Reddit post. On 4chan, an anonymous reply (No.801560361) had already posted a lower-case decryption, and
another reply called it “just a simple substitution cipher”. This page checks that reading and gives the key.</figcaption></figure>
</section>

<section>
<h2>The key</h2>
<p>The cipher alphabet is the normal alphabet with <b>M moved to the front</b>. That is a keyword alphabet with the one-letter keyword
M, probably chosen for <i>Manta</i> or <i>Mantis</i>. In effect, the letters A–M each shift back one place within that half of the
alphabet (A→M, B→A, C→B … M→L), and N–Z stay the same.</p>
<div class="scroll">{key_table()}</div>
<p class="small muted">Green: letters the key changes. Grey: letters that encipher to themselves.</p>
<ul>
<li>The {N_LETTERS} enciphered letters use plaintext letters {"".join(plain_used)}. J, Q, X and Z never occur. Their cipher values
(I, Q, X, Z) follow from the keyword-alphabet pattern rather than from the text.</li>
<li>The ten plaintext letters that occur in the second half of the alphabet ({"".join(fixed_seen)}) are all unchanged. That is why
words such as <span class="mono">TO</span>, <span class="mono">YOU</span>, <span class="mono">YOUR</span> and <span class="mono">TWO</span>
appear in clear in the ciphertext. Those words, plus the pattern of <span class="mono">GDKKO</span> = HELLO, give the key away quickly.</li>
<li>Putting the decrypted text back through the key reproduces the post letter for letter.</li>
</ul>
</section>

<section>
<h2>Line by line</h2>
{interlinear()}
<h3>Details</h3>
<ul>
<li><b>“Guide You”</b> is the only mixed-case text, and it is not enciphered: with the key it would have been
<span class="mono">FUHCD YOU</span>.</li>
<li><b>Digits</b> are kept: <span class="mono">4BGMN</span> = 4CHAN and <span class="mono">LMNTM169</span> = MANTA169.</li>
<li><b><span class="mono">M L</span></b> decodes to “A M”: “leave your email below with a m two spaces before it”. The wording is the
poster's. It probably means “with ‘am’ and two spaces”, a tag to mark replies.</li>
<li>The 4chan reply's decryption matches this one word for word. It only leaves out the digits (“chan”, “manta”) and the words
“Guide You”.</li>
</ul>
</section>

<section>
<h2>Try the key</h2>
<div class="tool">
<h3>Encode / decode</h3>
<textarea id="toolIn" rows="3">GDKKO TO TGD PDOPKD OE 4BGMN</textarea>
<div><button id="btnDec">Decode (cipher → plain)</button><button id="btnEnc">Encode (plain → cipher)</button></div>
<div class="out" id="toolOut"></div>
</div>
</section>

<section>
<h2>The Reddit comment's challenge</h2>
<div class="status open">Outer layers decoded; the core needs a key that was never posted</div>
<p>A commenter on the Reddit post, u/10110101010010, wrote: “Instead of using a sub cipher, should have encrypted it like this --”</p>
<pre class="blob">{COMMENT}</pre>
<p>When someone asked “Base64?”, the commenter replied “Some of it is”. Peeling it back:</p>
<ul>
<li><b>Base64, once</b>, gives another Base64 string followed by a newline. That is the output of a command-line
<span class="mono">… | base64</span>:
<pre class="blob">{inner}</pre></li>
<li><b>Base64, twice</b>, gives {len(core)} bytes of binary data:
<pre class="blob">{"<br>".join(hexrows)}</pre></li>
</ul>
<p>Those {len(core)} bytes are not text. {n_high} of them have the high bit set, and only {n_print} fall in the printable ASCII range. They
also carry no file signature: no OpenSSL <span class="mono">Salted__</span> header and no PGP packet tag. That is how the output of a
real cipher looks. {len(core)} bytes is 7 blocks of 8, which fits an 8-byte block cipher such as Blowfish or DES. It is not a whole
number of AES blocks. This matches the commenter's “Some of it is”: the two outer layers are Base64, and the inside is genuinely encrypted
with a key that was never shared. Unlike the 4chan cipher, it can't be read from the text alone, which was the commenter's point.</p>
</section>

<section class="small muted">
<h2 style="font-size:15px">Sources</h2>
<p>Reddit post: <a href="https://www.reddit.com/r/codes/comments/bxkbv2/from_4chanb_what_else_can_i_say/">r/codes bxkbv2</a>,
u/Mindraker, 6 June 2019. The thread was read from the Arctic Shift archive, since reddit.com refuses scripted reads.
The decryption is checked by <span class="mono">work/build_report.py</span>, which builds this page from
<span class="mono">work/ciphertext.txt</span>.</p>
</section>

</main>
<script>{JS}</script>
</body>
</html>
"""

with open(OUT, "w") as f:
    f.write(page)
print("wrote", os.path.normpath(OUT))
