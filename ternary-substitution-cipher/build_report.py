"""Build index.html and img/ for the ternary tile cipher (r/ciphers 1y99mo8, u/qwerasdf_idk).
Run: /opt/homebrew/bin/python3.11 build_report.py
"""
import os, sys, json, html
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from read_grid import read, values, GRIDS
from PIL import Image, ImageDraw, ImageFont

L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'
FONT = '/System/Library/Fonts/Supplemental/Arial Bold.ttf'

# ---------------- read both images ----------------
key_rows, _ = read('key')
ex_rows, _ = read('example')
assert '?' not in ''.join(key_rows[1:4]) and '?' not in ''.join(ex_rows), 'unreadable cell'
key_vals = values(key_rows, 1)[1:27]            # key columns 1..26; the alphabet-song lines put A..Z in order
KEY = dict(zip(L, key_vals))                     # letter -> value as drawn in the key
SLIPS = [(ch, L.index(ch) + 1, v) for ch, v in KEY.items() if v != L.index(ch) + 1]
assert SLIPS == [('U', 21, 18), ('X', 24, 21)], SLIPS
BYVAL = {}
for ch, v in KEY.items(): BYVAL.setdefault(v, []).append(ch)

# the example: two text lines of three cell rows each; column 0 is the margin
lines = [values(ex_rows, 1), values(ex_rows, 4)]
PLAIN = ['THE QUICK BROWN FOX', 'JUMPS OVER THE LAZY DOG']
DRAWN = ['THE QUICK BROWN FOX', 'JUMPS OVER THE LAZYDOG']     # as drawn: no blank column between LAZY and DOG
for vals, text in zip(lines, DRAWN):
    used = vals[1:1 + len(text)]
    assert used == [0 if ch == ' ' else KEY[ch] for ch in text], (used, text)
    assert all(v == 0 for v in vals[1 + len(text):])
ambiguous = sum(1 for vals in lines for v in vals if v == 18)

# ---------------- images ----------------
os.makedirs(os.path.join(HERE, 'img'), exist_ok=True)
font = ImageFont.truetype(FONT, 17)
ORANGE, GREEN = (194, 65, 12), (31, 111, 67)

# key with letter labels in its empty bottom row; the two slipped cells boxed
f, x0, y0, p, _, _ = GRIDS['key']
im = Image.open(os.path.join(HERE, f)).convert('RGB'); d = ImageDraw.Draw(im)
for i, ch in enumerate(L):
    c = i + 1
    d.text((x0 + (c + 0.5) * p, y0 + 4.5 * p), ch, fill=ORANGE if ch in 'UX' else GREEN, font=font, anchor='mm')
    if ch in 'UX':
        d.rectangle([x0 + c * p + 1, y0 + 2 * p + 1, x0 + (c + 1) * p - 1, y0 + 3 * p - 1], outline=ORANGE, width=3)
im.save(os.path.join(HERE, 'img', 'key_labeled.png'))

# example with a label strip under each line of text
f, x0, y0, p, ncol, _ = GRIDS['example']
src = Image.open(os.path.join(HERE, f)).convert('RGB')
strip = 30
cuts = [0, round(y0 + 4 * p), round(y0 + 7 * p), src.height]      # rows 0-3 | rows 4-6 | row 7
parts = [src.crop((0, a, src.width, b)) for a, b in zip(cuts, cuts[1:])]
out = Image.new('RGB', (src.width, src.height + 2 * strip), 'white')
yy, label_y = 0, []
for k, part in enumerate(parts):
    out.paste(part, (0, yy)); yy += part.height
    if k < 2: label_y.append(yy + strip // 2); yy += strip
d = ImageDraw.Draw(out)
for k, (vals, text) in enumerate(zip(lines, PLAIN)):
    ytxt = label_y[k]
    drawn = DRAWN[k]
    for c, v in enumerate(vals):
        if not v: continue
        ch = drawn[c - 1]
        d.text((x0 + (c + 0.5) * p, ytxt), ch, fill=ORANGE if v == 18 else GREEN, font=font, anchor='mm')
out.save(os.path.join(HERE, 'img', 'example_read.png'))

# ---------------- page pieces ----------------
def tiles_svg(digits_cols, cell=22, cls='tiles'):
    """digits_cols: list of (d1, d2, d3) columns -> stacked-cell SVG with checkerboard background."""
    w, h = len(digits_cols) * cell, 3 * cell
    o = f'<svg class="{cls}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" aria-hidden="true">'
    for c, col in enumerate(digits_cols):
        for r, dg in enumerate(col):
            x, y = c * cell, r * cell
            o += f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" class="{"ck" if (r + c) % 2 else "cw"}"/>'
            if dg == 1: o += f'<line x1="{x+2}" y1="{y+2}" x2="{x+cell-2}" y2="{y+cell-2}" class="st"/>'
            if dg == 2: o += f'<line x1="{x+2}" y1="{y+cell-2}" x2="{x+cell-2}" y2="{y+2}" class="st"/>'
    return o + '</svg>'
digits = lambda v: (v % 3, v // 3 % 3, v // 9)
cards = ''
for ch in L:
    v = KEY[ch]; pure = L.index(ch) + 1; slip = v != pure
    d1, d2, d3 = digits(v)
    note = f'<span class="n">drawn {v}, pattern {pure}</span>' if slip else f'<span class="n">{d1}·1 + {d2}·3 + {d3}·9</span>'
    cards += (f'<figure class="lc{" slip" if slip else ""}" title="{ch}: {v}{" (pattern gives " + str(pure) + ")" if slip else ""}">'
              f'{tiles_svg([digits(v)])}<figcaption><b>{ch}</b><span>{v}</span>{note}</figcaption></figure>')
slip_cmp = ''.join(f'<tr><td><b>{ch}</b></td><td>{tiles_svg([digits(v)])}</td><td class="mono">{v}</td>'
                   f'<td>{tiles_svg([digits(pv)])}</td><td class="mono">{pv}</td>'
                   f'<td>{"same as " + ", ".join(x for x in BYVAL[v] if x != ch) if len(BYVAL[v]) > 1 else "the pattern value of " + L[v - 1]}</td></tr>'
                   for ch, pv, v in SLIPS)
CFG = json.dumps({'key': KEY, 'rows': ex_rows[1:7]}, separators=(',', ':'))

CSS = r'''
:root{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#b4532a;--good:#1f6f43;--good-soft:#e1f1e7;--warn:#c2410c;--warn-soft:#fde7d9;--ck:#e8eef8;--cw:#ffffff;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}
@media (prefers-color-scheme: dark){:root{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#e8895c;--good:#6cc08b;--good-soft:#1c3025;--warn:#f0915a;--warn-soft:#3a2618;--ck:#26303d;--cw:#1b1f23}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.58 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}
header,main{max-width:1060px;margin:0 auto;padding:0 24px} header{padding-top:28px} main{padding-bottom:80px}
h1{font-size:26px;margin:0 0 4px} h1 .sub{display:block;font-size:14px;font-weight:400;color:var(--muted);margin-top:4px}
h2{font-size:20px;margin:0 0 6px} h3{font-size:16px;margin:18px 0 4px} section{margin-top:36px} a{color:var(--accent)} p{margin:6px 0 10px}
.status{display:inline-block;background:var(--good-soft);color:var(--good);border:1px solid var(--good);border-radius:6px;padding:6px 10px;font-weight:600;margin-top:10px}
.plain{font:600 19px/1.6 var(--mono);background:var(--panel);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:8px;padding:14px 20px;margin:12px 0}
.mono{font-family:var(--mono)} .muted{color:var(--muted)} .small{font-size:13px}
figure.photo{margin:10px 0} figure.photo img{max-width:100%;border:1px solid var(--line);border-radius:8px;background:#fff} figure.photo figcaption{font-size:13px;color:var(--muted)}
table{border-collapse:collapse;background:var(--panel);border:1px solid var(--line);border-radius:8px;font-size:14px}
th,td{padding:6px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:middle}
th{background:var(--soft);font-size:12.5px;color:var(--muted);font-weight:600}
.ck{fill:var(--ck)} .cw{fill:var(--cw)} .st{stroke:var(--ink);stroke-width:2.6;stroke-linecap:round}
.cards{display:flex;flex-wrap:wrap;gap:5px;margin:10px 0}
figure.lc{margin:0;width:76px;text-align:center;background:var(--soft);border:1px solid transparent;border-radius:7px;padding:6px 3px 4px}
figure.lc svg{display:block;margin:0 auto} figure.lc b{display:block;font:700 17px var(--mono);color:var(--good);margin-top:3px}
figure.lc span{display:block;font:12px var(--mono);color:var(--muted)} figure.lc .n{font-size:10.5px;line-height:1.3}
figure.lc.slip{background:var(--warn-soft);border-color:var(--warn)} figure.lc.slip b{color:var(--warn)}
.legend td{padding:4px 12px} .legend svg{vertical-align:middle}
.tool{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:14px 0}
.tool h3{margin-top:0}
.tool textarea{width:100%;font:15px/1.5 var(--mono);background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px 10px;resize:vertical}
.tool button{font:600 13px -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;background:var(--soft);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:5px 11px;cursor:pointer;margin:6px 6px 0 0}
.tool button:hover{border-color:var(--accent)}
.tool label{font-size:13px;color:var(--muted);margin-right:14px;white-space:nowrap}
.tool .note{font-size:13px;color:var(--warn);min-height:1em;margin:6px 0 0}
.tool .out{font:600 17px/1.6 var(--mono);background:var(--bg);border:1px solid var(--line);border-left:5px solid var(--good);border-radius:6px;padding:8px 14px;margin:10px 0 4px;white-space:pre-wrap;min-height:2.2em}
.scroll{overflow-x:auto;padding:4px 0}
#decSvg rect.hit{fill:transparent;cursor:pointer} #decSvg rect.hit:hover{fill:var(--accent);opacity:.18}
#decSvg text{font:700 13px var(--mono);fill:var(--good);text-anchor:middle} #decSvg text.amb{fill:var(--warn)}
.modes{margin:4px 0 2px}
'''

TOOL_JS = r'''
<script>
(function () {
const C = __CFG__, L = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ';
const $ = id => document.getElementById(id);
const mode = () => document.querySelector('input[name="mode"]:checked').value;   // "key" or "pattern"
const valOf = ch => mode() === 'key' ? C.key[ch] : L.indexOf(ch) + 1;
function letterOf(v) {
  if (v === 0) return ' ';
  if (mode() === 'pattern') return v <= 26 ? L[v - 1] : '?';
  const m = L.split('').filter(ch => C.key[ch] === v);
  return m.length ? m.join('/') : '?';
}
const dig = v => [v % 3, Math.floor(v / 3) % 3, Math.floor(v / 9)];

// lines: array of arrays of column values -> checkerboard SVG (optional label row under each line)
function tilesSVG(lines, cell, labels) {
  const cols = Math.max(1, ...lines.map(l => l.length)) + 2, lh = 3 * cell + (labels ? 22 : 0);
  const W = cols * cell, H = lines.length * lh + 2 * cell;
  let o = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">`;
  const sw = (cell * 0.11).toFixed(1);
  for (let y = 0; y < H; y += cell) for (let x = 0; x < W; x += cell)
    o += `<rect x="${x}" y="${y}" width="${cell}" height="${cell}" fill="${((x + y) / cell) % 2 ? '#e8eef8' : '#ffffff'}"/>`;
  lines.forEach((line, k) => {
    const y0 = cell + k * lh;
    line.forEach((v, i) => {
      const x = (i + 1) * cell;
      dig(v).forEach((d, r) => {
        const y = y0 + r * cell;
        if (d === 1) o += `<line x1="${x}" y1="${y}" x2="${x + cell}" y2="${y + cell}" stroke="#111" stroke-width="${sw}" stroke-linecap="round"/>`;
        if (d === 2) o += `<line x1="${x}" y1="${y + cell}" x2="${x + cell}" y2="${y}" stroke="#111" stroke-width="${sw}" stroke-linecap="round"/>`;
      });
      if (labels && v) o += `<text x="${x + cell / 2}" y="${y0 + 3 * cell + 16}" font-family="monospace" font-weight="700" font-size="14" text-anchor="middle" fill="${letterOf(v).length > 1 ? '#c2410c' : '#1f6f43'}">${letterOf(v)}</text>`;
    });
  });
  return o + '</svg>';
}

// ---- encoder ----
let encLines = [];
function encode() {
  const width = Math.max(4, Math.min(60, parseInt($('encW').value, 10) || 24));
  const dropped = new Set(); let t = '';
  for (const ch of $('encIn').value.toUpperCase()) {
    if (L.includes(ch)) t += ch; else if (/\s/.test(ch)) t += ' '; else dropped.add(ch);
  }
  const words = t.split(/ +/).filter(Boolean), out = [];
  let cur = '';
  for (const w of words) {
    for (let piece of w.match(new RegExp(`.{1,${width}}`, 'g'))) {
      if (!cur) cur = piece; else if (cur.length + 1 + piece.length <= width) cur += ' ' + piece; else { out.push(cur); cur = piece; }
    }
  }
  if (cur) out.push(cur);
  encLines = out.map(line => line.split('').map(ch => ch === ' ' ? 0 : valOf(ch)));
  $('encSvg').innerHTML = encLines.length ? tilesSVG(encLines, 26, $('encLab').checked) : '';
  $('encNote').textContent = dropped.size ? 'No tile for these, left out: ' + [...dropped].join(' ') : '';
}
$('encIn').addEventListener('input', encode); $('encW').addEventListener('input', encode); $('encLab').addEventListener('change', encode);
$('encDl').addEventListener('click', () => {
  if (!encLines.length) return;
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob([tilesSVG(encLines, 40, false)], { type: 'image/svg+xml' }));
  a.download = 'ternary-tiles.svg'; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 1000);
});
$('encToDec').addEventListener('click', () => {
  grid = Array.from({ length: NL * 3 }, () => Array(NC).fill(0));
  encLines.slice(0, NL).forEach((line, k) => line.slice(0, NC - 1).forEach((v, i) => dig(v).forEach((d, r) => grid[k * 3 + r][i + 1] = d)));
  drawDec(); $('decSvg').scrollIntoView({ block: 'center' });
});

// ---- decoder: click cells to cycle empty -> \ -> / ----
const NL = 2, NC = 24, CELL = 30, LH = 3 * CELL + 24;
let grid = Array.from({ length: NL * 3 }, () => Array(NC).fill(0));
function drawDec() {
  const W = NC * CELL, H = NL * LH;
  let o = '';
  for (let k = 0; k < NL; k++) for (let r = 0; r < 3; r++) for (let c = 0; c < NC; c++) {
    const x = c * CELL, y = k * LH + r * CELL, d = grid[k * 3 + r][c];
    o += `<rect x="${x}" y="${y}" width="${CELL}" height="${CELL}" class="${(r + c) % 2 ? 'ck' : 'cw'}"/>`;
    if (d === 1) o += `<line x1="${x + 2}" y1="${y + 2}" x2="${x + CELL - 2}" y2="${y + CELL - 2}" class="st" style="stroke-width:3.4"/>`;
    if (d === 2) o += `<line x1="${x + 2}" y1="${y + CELL - 2}" x2="${x + CELL - 2}" y2="${y + 2}" class="st" style="stroke-width:3.4"/>`;
    o += `<rect class="hit" x="${x}" y="${y}" width="${CELL}" height="${CELL}" data-r="${k * 3 + r}" data-c="${c}"><title>row ${r + 1}, column ${c + 1}</title></rect>`;
  }
  const texts = [];
  for (let k = 0; k < NL; k++) {
    let s = '';
    for (let c = 0; c < NC; c++) {
      const v = grid[k * 3][c] + 3 * grid[k * 3 + 1][c] + 9 * grid[k * 3 + 2][c], ch = letterOf(v);
      if (v) o += `<text x="${c * CELL + CELL / 2}" y="${k * LH + 3 * CELL + 17}" class="${ch.length > 1 ? 'amb' : ''}">${ch}</text>`;
      s += ch.length > 1 ? `[${ch}]` : ch;
    }
    texts.push(s.replace(/^ +| +$/g, ''));
  }
  const svg = $('decSvg');
  svg.setAttribute('width', W); svg.setAttribute('height', H); svg.setAttribute('viewBox', `0 0 ${W} ${H}`);
  svg.innerHTML = o;
  $('decOut').textContent = texts.filter(Boolean).join('\n');
}
$('decSvg').addEventListener('click', e => {
  const t = e.target.closest('rect.hit'); if (!t) return;
  const r = +t.dataset.r, c = +t.dataset.c; grid[r][c] = (grid[r][c] + 1) % 3; drawDec();
});
const loadExample = () => { grid = C.rows.map(s => s.split('').map(ch => ({ '.': 0, '\\': 1, '/': 2 })[ch])); drawDec(); };
$('decEx').addEventListener('click', loadExample);
$('decClear').addEventListener('click', () => { grid = grid.map(r => r.map(() => 0)); drawDec(); });
document.querySelectorAll('input[name="mode"]').forEach(x => x.addEventListener('change', () => { encode(); drawDec(); }));
encode(); loadExample();
window.__tt = { letterOf, valOf, dig, grid: () => grid };    // for testing
})();
</script>
'''.replace('__CFG__', CFG)

legend = (f'<table class="legend"><tr><th>cell</th><td>'
          f'<svg width="22" height="22" viewBox="0 0 22 22"><rect width="22" height="22" class="ck"/></svg> empty = 0</td>'
          f'<td><svg width="22" height="22" viewBox="0 0 22 22"><rect width="22" height="22" class="ck"/><line x1="2" y1="2" x2="20" y2="20" class="st"/></svg> “\\” = 1</td>'
          f'<td><svg width="22" height="22" viewBox="0 0 22 22"><rect width="22" height="22" class="ck"/><line x1="2" y1="20" x2="20" y2="2" class="st"/></svg> “/” = 2</td></tr></table>')

PAGE = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Ternary tile substitution cipher: solved</title>
<style>{CSS}</style>
</head>
<body>
<header>
<h1>Ternary tile substitution cipher<span class="sub">Diagonal strokes on a checkerboard grid, posted to r/ciphers as
<a href="https://www.reddit.com/r/ciphers/comments/1y99mo8/ternary_based_substitution_cipher_didnt_name_it/">“Ternary based substitution cipher, didn't name it yet”</a>
by u/qwerasdf_idk</span></h1>
<div class="status">Solved: each letter is its alphabet number written in base 3, one tile per digit</div>
</header>
<main>
<section>
<h2>Plaintext</h2>
<div class="plain">{"<br>".join(PLAIN)}</div>
<p>The example sentence is the familiar pangram, which uses every letter of the alphabet. The post gave two pictures: this sentence, and
a “letter pattern” with no letters written on it. That pattern turns out to be the alphabet in order, so reading the sentence is
a matter of matching columns.</p>
<figure class="photo"><img src="img/example_read.png" alt="The example sentence with each column's letter written underneath">
<figcaption>The example sentence, with the decoded letter under each column. <span style="color:var(--warn)">Orange</span>: the
{ambiguous} tiles that the key draws the same way for R and U (see below), read from context.</figcaption></figure>
</section>

<section>
<h2>How it works</h2>
<p>Each square of the grid holds one of three things, which makes it a ternary digit:</p>
{legend}
<p>A letter is one column of three squares. Read top to bottom, they are the units, the threes and the nines, so a column
stands for a number from 0 to 26. A = 1, B = 2 … Z = 26, and an empty column (0) is a space. For example, C = 3 is empty, “\\”,
empty: 0 + 1·3 + 0·9. Neighbouring strokes touch, so the text looks like a lattice of zigzags and diamonds rather than
separate letters.</p>
<p>The lines across the top of the key mark the verses of the alphabet song: ABCDEFG, HIJK, LMNOP, QRS, TUV, WXYZ. That is
what fixes the letter order, since the key has no letters written on it.</p>
<figure class="photo"><img src="img/key_labeled.png" alt="The key with a letter added under each column">
<figcaption>The key as posted, with letters added under the columns. The orange boxes mark the two squares that break the
pattern.</figcaption></figure>
<div class="cards">{cards}</div>
<p class="small muted">The creator adds that the same scheme works with any three-state tile, such as plus signs and crosses,
diamonds and squares, or coloured tiles.</p>
</section>

<section>
<h2>A slip in the key</h2>
<p>Every column of the key fits the base-3 pattern except two. In the middle row, the run of three “\\” that belongs under
U V W is drawn one column too far right, under V W X. The run of three “/” for X Y Z is left with only Y and Z. As a result:</p>
<table><tr><th>letter</th><th>as drawn</th><th>value</th><th>pattern</th><th>value</th><th>effect</th></tr>{slip_cmp}</table>
<p>The example sentence was written with the key exactly as drawn. The U in QUICK and in JUMPS is the same tile as the R in BROWN
and OVER, and the X in FOX has the value 21. Decoding with the clean pattern instead gives “THE QRICK BROWN FOU”. Telling R from U
needs context, but in this sentence context settles all four.</p>
<p class="small muted">One more small thing: there is no blank column between LAZY and DOG, so the drawn text runs them together.
The line break after FOX stands in for a space.</p>
</section>

<section id="tool">
<h2>Encode and decode</h2>
<div class="modes"><label><input type="radio" name="mode" value="key" checked> letters as drawn in the creator's key (U = R, X = 21)</label>
<label><input type="radio" name="mode" value="pattern"> clean base-3 pattern (U = 21, X = 24)</label></div>

<div class="tool">
<h3>Encode text</h3>
<textarea id="encIn" rows="2" spellcheck="false" aria-label="Text to encode">The quick brown fox jumps over the lazy dog</textarea>
<div><label>columns per line <input id="encW" type="number" min="4" max="60" value="24" style="width:56px"></label>
<label><input type="checkbox" id="encLab" checked> show letters</label>
<button id="encToDec">Send to the decoder</button><button id="encDl">Download as SVG</button></div>
<p class="note" id="encNote"></p>
<div class="scroll" id="encSvg"></div>
</div>

<div class="tool">
<h3>Decode</h3>
<p class="small muted" style="margin-top:0">Click a square to cycle it through empty, “\\” and “/”. The grid holds two lines of
three rows. A column that reads two ways under the creator's key shows both letters in orange.</p>
<div><button id="decEx">Load the example</button><button id="decClear">Clear</button></div>
<div class="scroll"><svg id="decSvg" role="group" aria-label="Decoder grid: click squares to set strokes"></svg></div>
<div class="out" id="decOut"></div>
</div>
</section>

<section>
<h2>Source</h2>
<p class="small">Files: <code>example.png</code> and <code>key.png</code> (the two pictures from the post), <code>read_grid.py</code>
(reads every square by sampling ink along its two diagonals; no square is ambiguous), <code>build_report.py</code> (this page;
it checks that the key and the sentence decode as described).</p>
</section>
</main>
{TOOL_JS}
</body>
</html>
'''
open(os.path.join(HERE, 'index.html'), 'w', encoding='utf8').write(PAGE)
print('slips', SLIPS, '| R/U tiles', ambiguous)
print(' / '.join(PLAIN))
