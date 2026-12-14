"""Build the self-contained report index.html (inline CSS/JS, images as data URIs).
Usage (from the folder root): /opt/homebrew/bin/python3.11 -I work/build_report.py"""
import os, io, json, base64, html
import numpy as np
from PIL import Image, ImageOps

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
P = lambda *a: os.path.join(ROOT, *a)
IMG = P('img', 'r55b2elmrg7i1.jpeg')
im = Image.open(IMG).convert('RGB')
tr = json.load(open(os.path.join(HERE, 'transcription.json')))
tokens = json.load(open(P('results', 'tokens.json')))
key = {k: v for k, v in json.load(open(os.path.join(HERE, 'key.json'))).items() if not k.startswith('_')}
dec = json.load(open(P('results', 'decoded.json')))
val = json.load(open(P('results', 'validate.json')))
scr = json.load(open(P('results', 'screens.json')))
mini = json.load(open(P('results', 'mini_dict.json')))

def uri(img, fmt='JPEG', q=82):
    b = io.BytesIO()
    if fmt == 'JPEG': img.convert('RGB').save(b, 'JPEG', quality=q)
    else: img.save(b, 'PNG', optimize=True)
    return f'data:image/{fmt.lower()};base64,' + base64.b64encode(b.getvalue()).decode()

esc = html.escape
LINES = ['L1', 'L1c', 'L2', 'L3', 'L4', 'L5', 'L6']
LINE_LABEL = {'L1': 'line 1', 'L1c': 'line 1 (wrapped)', 'L2': 'line 2', 'L3': 'line 3', 'L4': 'line 4', 'L5': 'line 5', 'L6': 'line 6'}

# ---- per-line centre fit (for uniform token crops that keep dot heights)
fit = {}
for nm in LINES:
    pts = [((t['box'][0] + t['box'][2]) / 2, (t['box'][1] + t['box'][3]) / 2) for t in tokens
           if t['line'] == nm and t['flag'] in ('', 'del') and t['id'] not in ('D4', 'TA', 'TB', 'D3', 'DS', 'EQ')]
    xs, ys = np.array(pts).T
    fit[nm] = np.polyfit(xs, ys, 1) if len(xs) > 2 else (0, ys.mean())
SC = 0.42
def token_crop(t):
    x0, y0, x1, y1 = t['box']; cx = (x0 + x1) / 2
    cy = (y0 + y1) / 2 if t['flag'] == 'ins' else float(np.polyval(fit[t['line']], cx))
    c = im.crop((x0 - 10, int(cy - 78), x1 + 10, int(cy + 78)))
    c = ImageOps.autocontrast(c.convert('L'), cutoff=1)
    return c.resize((max(8, int(c.width * SC)), int(c.height * SC)), Image.LANCZOS)

# ---- reading: attach word index / sound / gloss to every token of the final reading
glossmap = {d['line']: d for d in dec}
tok_js = []
order = {'L1': 0, 'L1c': 0}
wi = {nm: 0 for nm in LINES}
merged_words = {'L1': 0}
cur_word = {}
# walk the final reading line by line (L1 + L1c share the word counter)
for nm in LINES:
    rl = 'L1' if nm in ('L1', 'L1c') else nm
    d = glossmap[rl]
    if nm == 'L1c':
        pass
    k = cur_word.get(rl, 0); started = cur_word.get(rl + '_started', False)
    for t in [t for t in tokens if t['line'] == nm]:
        rec = dict(line=nm, pos=t['pos'], id=t['id'], flag=t['flag'], box=t['box'])
        if t['flag'] in ('', 'ins'):
            if t['id'] == 'G':
                if started: k += 1; started = False
                rec.update(sound='␣', gloss='(word divider)')
            else:
                started = True
                rec.update(sound=key[t['id']]['sound'], gloss=d['gloss'][k], word=k)
        elif t['flag'] == 'del':
            rec.update(sound=key[t['id']]['sound'], gloss='struck out: “like” (copied from line 4 by mistake)')
        else:
            rec.update(sound='', gloss='smudge (OP: a 3-year-old “tried to help”) — not a character')
        tok_js.append(rec)
    cur_word[rl] = k; cur_word[rl + '_started'] = started

# ---- photo for the visualizer (crop to the written area)
CX0, CY0, CX1, CY1 = 80, 930, 3120, 2780
photo = im.crop((CX0, CY0, CX1, CY1)); PW = 1500
photo_s = photo.resize((PW, int(photo.height * PW / photo.width)), Image.LANCZOS)
for r in tok_js:
    x0, y0, x1, y1 = r['box']
    r['pct'] = [round((x0 - 6 - CX0) / photo.width * 100, 3), round((y0 - 6 - CY0) / photo.height * 100, 3),
                round((x1 - x0 + 12) / photo.width * 100, 3), round((y1 - y0 + 12) / photo.height * 100, 3)]
    r['img'] = uri(token_crop(r), 'JPEG', 80)
    del r['box']

full_small = im.resize((780, 1040), Image.LANCZOS)
crib = Image.open(P('results', 'crib_showthrough.png'))

# representative glyph per class (first ordinary occurrence)
rep = {}
for r in tok_js:
    if r['flag'] == '' and r['id'] not in rep: rep[r['id']] = r['img']
for r in tok_js:
    if r['id'] not in rep and r['flag'] == 'ins': rep[r['id']] = r['img']
counts = {}
for r in tok_js:
    if r['flag'] in ('', 'ins'): counts[r['id']] = counts.get(r['id'], 0) + 1
gid_order = sorted(counts, key=lambda g: -counts[g])

# ARPAbet -> glyph for the encoder
A2G = {'M': 'H', 'AY': 'X', 'F': 'LP', 'R': 'SV', 'EH': 'D4', 'N': 'R', 'D': 'V', 'S': 'L', 'Z': 'DS', 'HH': 'Z', 'AE': 'GT',
       'V': 'BS', 'L': 'AT', 'T': 'J', 'IY': 'T', 'K': 'W', 'AA': 'EQ', 'AO': 'EQ', 'G': 'SG', 'AH1': 'D3', 'AH0': 'Q',
       'AH2': 'D3', 'OW': 'O', 'B': 'N', 'IH': 'TA', 'EY': 'K', 'DH': 'LT', 'ER': 'Q SV'}

data = dict(tokens=tok_js, key=key, rep=rep, counts=counts, order=gid_order, dict=mini, a2g=A2G, decoded=dec)

# ---------------- HTML pieces
def glyph_img(g, h=40):
    return f'<img class="g" style="height:{h}px" src="{rep[g]}" alt="{esc(g)}" title="{esc(g)} = /{esc(key[g]["sound"])}/">'

result_rows = ''
for d in dec:
    ws = []
    for w, s, gl in zip(d['glyph_words'], d['sounds'], d['gloss']):
        ws.append(f'<span class="w"><span class="wg">{"".join(glyph_img(g, 30) for g in w)}</span>'
                  f'<span class="ws">/{esc(s.replace("-", ""))}/</span><span class="we">{esc(gl)}</span></span>')
    result_rows += f'<div class="rline"><span class="ln">{d["line"].replace("L", "")}</span>{"".join(ws)}</div>\n'

plain_text = '<br>'.join(esc((lambda s: s[:1].upper() + s[1:])(' '.join(d['gloss']))) for d in dec)

key_rows = ''
for g in gid_order:
    k = key[g]
    key_rows += (f'<tr data-g="{g}"><td>{glyph_img(g, 44)}</td><td><code>{g}</code></td><td>{esc(k["shape"])}</td>'
                 f'<td class="snd">/{esc(k["sound"])}/</td><td>{esc(" / ".join(k["arpa"]) or "—")}</td><td>{counts[g]}</td><td>{esc(k["eg"])}</td></tr>\n')
by_sound = {}
for g in gid_order: by_sound.setdefault(key[g]['sound'], []).append(g)
SOUND_ORDER = ['a', 'ā', 'b', 'd', 'e', 'ê', 'ē', 'f', 'g', 'h', 'i', 'ī', 'k', 'l', 'm', 'n', 'o', 'ō', 'ŏ', 'r', 's', 't', 'th', 'u', 'v', 'z', 'ə', '?', ' ']
snd_rows = ''
for s in SOUND_ORDER:
    if s not in by_sound: continue
    gs = by_sound[s]
    lab = 'word divider' if s == ' ' else ('unresolved' if s == '?' else '/' + s + '/')
    arp = sorted({a for g in gs for a in key[g]['arpa']})
    snd_rows += f'<tr><td class="snd">{esc(lab)}</td><td>{esc(" ".join(arp)) or "—"}</td><td>{"".join(glyph_img(g, 36) + f"<code>{g}</code> " for g in gs)}</td></tr>\n'
missing = 'p, w, y, j (judge), ch, sh, ng, voiceless th (thin), oo (boot), oo (book), ow (cow), oy (boy), zh, er'

trans_html = ''
for nm in LINES:
    cells = ''
    for r in [r for r in tok_js if r['line'] == nm]:
        cls = 'tk ' + {'': '', 'ins': 'ins', 'del': 'del', 'smudge': 'smudge'}[r['flag']] + (' div' if r['id'] == 'G' else '')
        lab = r['id'] if r['flag'] != 'smudge' else '✳'
        cells += (f'<span class="{cls}" data-g="{r["id"]}" title="{esc(nm)} #{r["pos"]}: {esc(r["id"])} → /{esc(r.get("sound", ""))}/ — {esc(r.get("gloss", ""))}">'
                  f'<img src="{r["img"]}"><b>{esc(lab)}</b><i>{esc(r.get("sound", "")) if r["flag"] != "smudge" else "–"}</i></span>')
    trans_html += f'<div class="tline"><div class="tlab">{LINE_LABEL[nm]}</div><div class="tcells">{cells}</div></div>\n'

inv_html = ''
for g in gid_order:
    occ = ''.join(f'<img src="{r["img"]}" title="{r["line"]} #{r["pos"]}{" (inserted)" if r["flag"] == "ins" else ""}">' for r in tok_js if r['id'] == g and r['flag'] in ('', 'ins'))
    inv_html += f'<tr data-g="{g}"><td><code>{g}</code><br><span class="snd">/{esc(key[g]["sound"])}/</span></td><td>{counts[g]}</td><td class="occ">{occ}</td></tr>\n'

pw = val['per_word']
val_rows = ''
for (wg, matches), d_gl in zip(pw, [g for d in dec for g in d['gloss']]):
    val_rows += f'<tr><td><code>{esc(wg)}</code></td><td>{esc(d_gl)}</td><td>{esc(", ".join(matches[:5])) if matches else "<i>no exact CMUdict match</i>"}</td></tr>'
nullc = val['null_counts']

def fmt(v): return f'{v:,.0f}'
def rng(a): return f'{fmt(min(a))}–{fmt(max(a))}'
s1, s2, s3, s4 = scr['letters_nospace_5gram'], scr['letters_G_as_space_5gram'], scr['phonemes_nospace_4gram'], scr['phonemes_G_as_space_4gram']
screen_rows = f'''
<tr><td>English letters, no word breaks (5-grams)</td><td>{fmt(s1['real_fwd'])}</td><td>{fmt(s1['real_rev'])}</td><td>{rng(s1['controls_fwd'])} (98–100% correct)</td><td>{rng(s1['controls_rev'])}</td><td>reject: real ≈ its own reversal, far below controls</td></tr>
<tr><td>English letters, G = space (5-grams with spaces)</td><td>{fmt(s2['real_fwd'])}</td><td>{fmt(s2['real_rev'])}</td><td>{rng(s2['controls_fwd'])} (98–100%)</td><td>{rng(s2['controls_rev'])}</td><td>reject: below every control; output nonsense</td></tr>
<tr><td>English phonemes, no word breaks (CMUdict 4-grams)</td><td>{fmt(s3['real_fwd'])}</td><td>{fmt(s3['real_rev'])}</td><td>{rng(s3['controls_fwd'])} (15–63%)</td><td>{rng(s3['controls_rev'])}</td><td>test too weak to decide</td></tr>
<tr class="hit"><td>English phonemes, G = space (CMUdict 4-grams with spaces)</td><td>{fmt(s4['real_fwd'])}</td><td>{fmt(s4['real_rev'])}</td><td>{rng(s4['controls_fwd'])} (70–89%)</td><td>{rng(s4['controls_rev'])}</td><td><b>fits:</b> inside the control range, big forward/backward gap, 9 of 16 restarts land on the same key</td></tr>'''

def read(p): return open(p, encoding='utf-8').read()
vs = read(P('results', 'variant_screen.txt')).strip().split('\n')[1:]
ls = read(P('results', 'language_screen.txt')).strip().split('\n')

CSS = r'''
body{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Helvetica,Arial,sans-serif;max-width:1180px;margin:0 auto;padding:18px 22px 60px;color:#1d2330;line-height:1.5;background:#fbfaf7}
h1{font-size:1.75em;margin:.2em 0 .1em}h2{margin-top:2.1em;border-bottom:2px solid #d9d3c4;padding-bottom:.15em}h3{margin-top:1.4em}
.sub{color:#5b6170}.badge{display:inline-block;background:#1e7d43;color:#fff;border-radius:4px;padding:1px 9px;font-weight:600;font-size:.85em;vertical-align:middle}
.box{background:#fff;border:1px solid #ddd6c6;border-radius:8px;padding:14px 18px;margin:12px 0}
.result{border-left:6px solid #1e7d43}.plain{font-size:1.32em;font-family:Georgia,serif;line-height:1.55;margin:6px 0 10px}
.rline{display:flex;flex-wrap:wrap;align-items:flex-end;gap:4px 14px;padding:8px 0;border-bottom:1px dashed #e3ddcf}
.ln{font-weight:700;color:#8a7f66;width:1.4em}.w{display:inline-flex;flex-direction:column;align-items:center}
.wg{display:flex;align-items:flex-end;background:#f4f0e6;border-radius:4px;padding:2px 3px}.wg img.g{margin:0 1px}
.ws{font-family:Menlo,Consolas,monospace;font-size:.82em;color:#7a4a00}.we{font-weight:600}
img.g{vertical-align:middle;border-radius:2px}
table{border-collapse:collapse;margin:8px 0;font-size:.93em}td,th{border:1px solid #ddd6c6;padding:3px 7px;vertical-align:middle}th{background:#efe9dc}
tr.hit td{background:#e9f6ee}.snd{font-family:Menlo,Consolas,monospace;color:#7a4a00;font-weight:600}
code{background:#f1ede3;padding:0 3px;border-radius:3px;font-size:.92em}
#viz{position:relative;display:inline-block;width:100%;max-width:1500px}#viz img{width:100%;display:block}
#viz .bx{position:absolute;border:1.5px solid rgba(214,40,40,.75);border-radius:3px;cursor:pointer}
#viz .bx.div{border-color:rgba(40,90,214,.8)}#viz .bx.del{border-style:dashed;border-color:#888}#viz .bx.smudge{border-color:#bbb;border-style:dotted}
#viz .bx.ins{border-color:#d07a00}#viz .bx.hl{background:rgba(255,215,0,.45);border-width:3px}
#viz .bx span{position:absolute;left:0;top:-1.45em;font:600 11px/1.2 Menlo,monospace;background:rgba(255,255,255,.9);color:#a01010;padding:0 2px;white-space:nowrap;border-radius:2px}
#viz.nolab .bx span{display:none}#tip{position:fixed;pointer-events:none;background:#222;color:#fff;padding:5px 8px;border-radius:5px;font-size:13px;display:none;z-index:9;max-width:360px}
.ctl label{margin-right:14px}.tline{display:flex;margin:8px 0;align-items:flex-start}.tlab{width:118px;flex:none;font-weight:600;color:#6b6250;padding-top:18px}
.tcells{display:flex;flex-wrap:wrap;gap:2px}.tk{display:inline-flex;flex-direction:column;align-items:center;border:1px solid #e2dccd;background:#fff;border-radius:3px;padding:1px}
.tk img{height:66px}.tk b{font:600 10px Menlo,monospace;color:#444}.tk i{font:600 12px Menlo,monospace;color:#7a4a00;font-style:normal}
.tk.div{background:#eef3ff}.tk.del{opacity:.55;background:#eee}.tk.ins{background:#fff3df}.tk.smudge{opacity:.5}
.tk.hl{outline:3px solid #f2c200}td.occ img{height:58px;margin:1px;border:1px solid #e2dccd}
textarea{width:100%;font-family:Menlo,Consolas,monospace;font-size:13px;box-sizing:border-box}
.out{background:#fff;border:1px solid #ddd6c6;border-radius:6px;padding:8px;margin-top:6px;min-height:40px}
.ow{display:inline-flex;flex-direction:column;align-items:center;margin:4px 8px 4px 0;vertical-align:top}
.ow .gl{display:flex;align-items:flex-end;background:#f4f0e6;padding:2px;border-radius:4px}.ow .gl img{height:34px}
.ph{display:inline-block;border:1px dashed #b33;color:#b33;font:600 11px Menlo,monospace;padding:6px 3px;margin:0 1px;border-radius:3px}
.ow small{font-family:Menlo,monospace;color:#7a4a00}.ow em{font-size:.85em;color:#2b5d34;font-style:normal}
.note{font-size:.9em;color:#5b6170}.warn{color:#9a5b00}
button{font-size:14px;padding:3px 10px;margin:4px 6px 4px 0;cursor:pointer}
.fig{max-width:100%;border:1px solid #ddd6c6;border-radius:4px}
'''

page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Custom Symbol/Language Encryption — solved (phonetic alphabet)</title>
<style>{CSS}</style></head><body>
<h1>“Custom Symbol/Language Encryption” <span class="badge">SOLVED</span></h1>
<div class="sub">r/ciphers post <a href="https://www.reddit.com/r/ciphers/comments/1ykfhtp/custom_symbollanguage_encryption/">1ykfhtp</a> by u/Practical_Ad8823, 14 Dec 2026 (flair “Challenge”). Report written 2026-12-14; updated the same day after the song was identified.</div>

<div class="box result">
<p style="margin:.2em 0">The page is a section of song lyrics written in a home-made <b>phonetic</b> alphabet: one glyph per <i>speech sound</i>, not per letter, with the <b>G-like glyph used as the word space</b>. Read with the key below, it says:</p>
<div class="plain">{plain_text}</div>
<p style="margin:.3em 0" class="note">Line 1 wraps onto a second written line on the photo. <b>The song is “Hush” (feat. Mizz Fish) by kroh</b>: a single released 28 March 2021, also on the 2022 album <i>Unfinished Symphony</i> (<a href="https://music.apple.com/us/album/hush-feat-mizz-fish/1561000748?i=1561000750">Apple Music</a>). The collection's maintainer identified it after the first version of this report, from the lyrics and chords page at <a href="https://ukutabs.com/k/kroh/hush-feat-mizz-fish/">ukutabs.com</a>. That page refuses automated fetches, so I checked the decoded text against the song's lyric files in LRCLIB instead (<a href="https://lrclib.net/api/get/5167968">entry 5167968</a>). The six written lines are the song's first five lines, in order, with “secret nobility” moved to a line of its own. The song settles two words:</p>
<ul class="note" style="margin:.2em 0">
<li><b>down*</b>: the song has “Masks down, gloves on”. The writer spelled the word with five glyphs, <i>d-r-o-n-⦶</i>, which is not a phonetic spelling of “down”, so it may reflect a mishearing (something like “drown…”). The last glyph (⦶) occurs nowhere else, and its value is still open. The first version's guess, “drawn”, was wrong.</li>
<li><b>good</b>: LRCLIB's lyrics read “Chaos is a good”. The glyph word <i>g-⁝-d</i> uses the vowel glyph of <i>gloves</i> and <i>the</i>, not the “=” vowel of <i>on</i>, so it fits <i>good</i> better than <i>god</i>, the first version's reading. The key now gives ⁝ the vowels of <i>gloves</i> and <i>good</i> (ARPAbet AH and UH).</li></ul>
<p style="margin:.3em 0" class="note">“instabilit(y)” is spelled without its final <i>ē</i>, because line 4 runs into the edge of the paper.</p>
</div>
<div class="box">{result_rows}</div>

<p><b>How sure is this?</b> All 28 sound glyphs stay consistent across their 105 uses. With the key, <b>{val['real_key_words_read']} of the {val['n_words']}</b> glyph-words are exact CMUdict pronunciations of common English words. The same key shuffled among the glyphs averaged {val['null_mean']:.1f} such words, and never more than {val['null_max']}, over 2,000 shuffles. Four more are near-misses that a phonetic speller would write anyway (<i>violent</i> written v-ī-l-e-n-t, for example). There is also an independent check. A sheet underneath shows through the paper, with a line in the same script above the plain-English words “Hello my name is …”. Read with this key, that line says <i>h-e-l-o / m-ī / n-ā-m / i-z</i> (<a href="#crib">see below</a>). The writer's own correction in line 1 also fits: <i>like</i> was struck out and replaced by <i>have</i>.</p>

<h2 id="key">The key (complete)</h2>
<p>There are 29 glyph types. Glyph ids such as <code>SV</code> or <code>TA</code> are just names I gave the shapes. The sounds use simple notation: ā ē ī ō are the “long” vowels of <i>name, see, my, no</i>; ə is the unstressed “uh”. The second column gives the CMUdict (ARPAbet) phonemes the glyph matched in this text.</p>
<h3>Glyph → sound</h3>
<table><tr><th>glyph</th><th>id</th><th>shape</th><th>sound</th><th>ARPAbet</th><th>uses</th><th>where</th></tr>
{key_rows}</table>
<h3>Sound → glyph</h3>
<table><tr><th>sound</th><th>ARPAbet</th><th>glyph(s)</th></tr>
{snd_rows}</table>
<p class="note">These sounds don't occur in this text, so their glyphs are unknown: {missing}. Spelling habits worth knowing:
<ul class="note"><li>The plural or verb ending <i>-s/-z</i> after a consonant is written with the <i>s</i> glyph <code>L</code> (friends, tendencies, there's). The dash <code>DS</code> is used for the <i>z</i> of <i>is</i> and <i>gloves</i>.</li>
<li>Two glyphs carry an <i>a</i> sound: <code>GT</code> (&gt;) in have, masks, chaos and tendencies, and <code>Q</code> (slanted 7) for the schwa in “a” and “instability”.</li>
<li>Two glyphs carry an <i>ā/ê</i> sound: <code>K</code> (⊣) in chaos and grace, and <code>TR</code> (∀) in there's and in “name” on the sheet underneath.</li>
<li>Three of the four dot clusters are vowels: ∷ = e, ∴ = i, ⁝ = u. The mirror-image ∵ is the unstressed o in “irony”.</li></ul></p>

<h2 id="viz-h">Interactive photo</h2>
<p>Every transcribed glyph has a box: red for sound glyphs, blue for the word divider, orange for the correction written above line 1, dashed grey for the struck-out glyphs. Hover over a box to see its reading. Click a glyph in the key or inventory tables to highlight every place it occurs.</p>
<div class="ctl"><label><input type="radio" name="lab" value="sound" checked> show sounds</label><label><input type="radio" name="lab" value="id"> show glyph ids</label><label><input type="radio" name="lab" value="none"> no labels</label><button id="clr">clear highlight</button></div>
<div id="viz"><img src="{uri(photo_s, 'JPEG', 80)}" alt="the notebook page"></div>
<div id="tip"></div>

<h2>Source material</h2>
<div class="box"><b>Post title:</b> Custom Symbol/Language Encryption<br><b>Author:</b> u/Practical_Ad8823 · <b>Posted:</b> 2026-12-14 05:52 UTC · <b>Flair:</b> Challenge<br>
<b>Body:</b> <i>“I made this encryption system on my own and have only finished the information communication part of the text. This is a translated section of a song I like and was wondering if anyone is willing to try breaking the encryption. I'm basicly new to posting so please forgive me for anything I did wrong.”</i><br>
<b>Image:</b> <a href="https://i.redd.it/r55b2elmrg7i1.jpeg">https://i.redd.it/r55b2elmrg7i1.jpeg</a> (3120×4160, saved as <code>img/r55b2elmrg7i1.jpeg</code>)</div>
<p><b>Comments</b> (read through the Arctic Shift archive; all 8 were re-checked at the end of the work, and none proposes a solution):</p>
<ul>
<li><b>u/Practical_Ad8823</b> (OP): “I don't know if this is enough charicters so if you guys need I can spend some more time translateing more things…”</li>
<li><b>u/fil571</b> asked whether the mark between the G-like glyph and the ⌋ at the end of line 1 is a character. OP: <i>“Just a smudge cause a 3 year old tried to help.”</i> It is left out of the reading (✳ in the transcription).</li>
<li><b>u/MoonMap</b>: “Is the song in English or translated to English? Are the dot groups (:, ::, :., ¦) letters themselves or a variation on the symbol next to them?” The answer turns out to be that the song is in English, and the dot groups are vowel sounds in their own right.</li>
<li>AutoModerator (rules reminder).</li></ul>
<p>The OP's other activity (two Oct 2026 posts looking for a forgotten Android roguelike) has nothing about this script.</p>
<img class="fig" src="{uri(full_small, 'JPEG', 78)}" alt="full photo" style="max-width:420px">

<h2 id="trans">Glyph-by-glyph transcription</h2>
<p>There are 123 glyphs in the final reading: 105 sound glyphs and 18 word dividers. The dividers are on a blue background. The orange cells are the correction written above line 1, the grey cells are the three glyphs struck out under it, and ✳ is the smudge. Hover over any cell for its position and reading. A plain-text copy is in <code>results/transcription.txt</code>.</p>
{trans_html}
<p class="note">Uncertain readings: none of the sound glyphs is in doubt. The dot clusters were checked at 3–4× zoom. The two ∷ groups in line 1 and the one at the start of the wrapped line have a faint fourth dot, too small for the automatic detector, which was added by hand. The last ∴ of line 4 likewise has a faint top dot. <code>Q</code> (two uses) is kept apart from <code>SV</code> (⌉) and <code>GT</code> (&gt;) because its stem is slanted and short. The key confirms the split: Q is a vowel, SV is r and GT is a.</p>

<h2>Glyph inventory (all occurrences)</h2>
<table><tr><th>id / sound</th><th>n</th><th>every occurrence (crops from the photo)</th></tr>
{inv_html}</table>

<h2 id="evidence">Evidence and controls</h2>
<h3>1. Dictionary test</h3>
<p>For each of the 24 G-delimited glyph-words, I looked for any of the 60,000 most common English words (Norvig's count_1w) whose CMUdict pronunciation, with stress removed, has the same length and a phoneme in each position that the key allows for that glyph. The real key reads <b>{val['real_key_words_read']}/{val['n_words']}</b>. For the null, I shuffled the same sound sets among the 28 sound glyphs, 2,000 times. The shuffled keys read on average {val['null_mean']:.2f} words, at most {val['null_max']}, and the distribution was {esc(json.dumps(nullc))}. That puts the real key far outside the null.</p>
<table><tr><th>glyph word</th><th>reading</th><th>CMUdict words with exactly this pronunciation (key-compatible)</th></tr>{val_rows}</table>
<p class="note">The five non-matches are explained as follows. <i>violent</i> is written with 6 sounds (CMU: V AY AH L AH N T). <i>secret</i> uses the e glyph for CMU's schwa. <i>nobility</i> and <i>instabilit(y)</i> are written with i where CMU has a schwa, and the last one also lacks its final ē at the paper edge. <i>down*</i> is written <i>d-r-o-n-⦶</i>, which is not the dictionary pronunciation of “down” (see the result box).</p>

<h3 id="crib">2. Independent check from the sheet underneath</h3>
<p>Two lines in normal (not mirror) orientation show faintly through the paper, so they are on the sheet below. I enhanced them by subtracting the background and masking the front ink. One line is in the same glyph script. Two ruled lines below it, in ordinary handwriting, is <i>“Hello my name is …”</i>; the name is cropped off here. Every glyph that can be made out in the script line agrees with the key read off the song: <code>Z</code> h · <code>∷</code> e · <code>@</code> l · (dot cluster, o) · <b>G</b> · <code>H</code> m · <code>x</code> ī · <b>G</b> · <code>R</code> n · <code>∀</code> ā · <code>H</code> m · <b>G</b> · <code>∴</code> i · <code>—</code> z · <b>G</b>. That reads <i>hello my name is</i>, so the script line is the writer's test translation of the sentence below it. This gives a confirmation that does not depend on the lyrics at all.</p>
<img class="fig" src="{uri(crib.convert('RGB'), 'JPEG', 85)}" alt="enhanced show-through">

<h3>3. The writer's correction</h3>
<p>Line 1 first continued <code>AT X W</code> (<i>l-ī-k</i>, “like”). That is exactly what follows the same opening, “my friends”, in line 4. The writer struck it out and wrote <code>Z GT BS</code> (<i>h-a-v</i>, “have”) above it. So the slip was copying line 4's wording into line 1, which only makes sense if the two lines begin with the same words.</p>

<h3>4. Statistical screens</h3>
<p>Before the phonetic reading was found, I ran an AZdecrypt-style homophonic solver (simulated annealing over glyph→unit keys; see <code>work/azsolve27.c</code> and <code>work/azsolveX.c</code>) on the transcription under several models. Each model was calibrated on planted controls: 123-unit texts of the same kind, enciphered into 29 symbols, run with the same settings, and also run reversed.</p>
<table><tr><th>model</th><th>real</th><th>real reversed</th><th>controls</th><th>controls reversed</th><th>verdict</th></tr>{screen_rows}</table>
<p class="note">Re-segmenting the dots (attached to the next glyph, attached to the previous one, dropped, or all one symbol), dropping G as a null, reversing each word and swapping letter pairs all stayed at their own reversal (<code>results/variant_screen.txt</code>). The same was true of letter 5-grams for Danish, Dutch, English, Finnish, French, German, Italian, Portuguese, Spanish and Swedish (<code>results/language_screen.txt</code>). The phoneme model with G as the space was the only one that behaved like its controls. Its best key already produced <i>tuntinsees</i> (≈ tendencies), <i>secret nobility</i>, <i>like instabilit</i>, <i>is a</i> and <i>in the iranee</i> (≈ irony). The full reading was finished by hand from those fragments.</p>

<h2 id="tool">Decoder / encoder</h2>
<div class="box">
<b>Decode glyph ids.</b> Separate glyphs with spaces, use <code>G</code> for the word space and <code>/</code> for a new line. For each word, the tool shows the sounds and the common English words (from an embedded 6,000-word CMUdict list) whose pronunciation fits the key.<br>
<textarea id="din" rows="5"></textarea><br><button id="dbtn">Decode</button><button id="dload">Load the page's transcription</button>
<div class="out" id="dout"></div></div>
<div class="box">
<b>Encode English.</b> Each word is looked up in the embedded pronunciation list (6,000 most common words plus the words of this text) and written with the glyph for each sound. The writer's text never uses some sounds (p, w, y, sh, ch, j, ng, th in “thin”, oo, ow, oy, zh); those appear as dashed boxes with the ARPAbet name. Words missing from the list are shown as <span class="ph">?word</span>.<br>
<textarea id="ein" rows="3">there's grace in the irony</textarea><br><button id="ebtn">Encode</button>
<div class="out" id="eout"></div></div>

<h2>How it was found</h2>
<ol>
<li><b>Transcription.</b> I found ink components on the full-resolution photo (<code>work/components.py</code>), grouped them into glyphs by hand (<code>work/transcription.json</code>), checked every dot cluster at 3–4× zoom, and built contact sheets per class (<code>results/glyphs/</code>). That gives 29 glyph types and 123 glyphs. The G-like glyph is 15% of the text, never starts a written line, and ends one only where line 1 wraps.</li>
<li><b>Structure.</b> Lines 1 and 4 share their first 10 glyphs, plus the struck-out continuation. Lines 3 and 4 share their last 5 glyphs, <code>N TA AT TA J</code>. With the dots as separate units, every glyph type is consistent.</li>
<li><b>Letter substitution is ruled out.</b> A plain substitution (homophonic allowed) of English letters, with or without G as the space, and of nine other European languages, scored no better than its own reversal. Calibrated controls of the same size solve at 98–100% and lose 1,700–6,500 points when reversed. Several re-segmentations of the dots failed the same way.</li>
<li><b>Phonemes fit.</b> I transcribed English (Norvig's big.txt) into phonemes with CMUdict and rebuilt the solver with an arbitrary alphabet (<code>work/azsolveX.c</code>). The model “glyph = phoneme, G = space” put the real text inside the range of phonetic controls. Its best key read the line 3/4 rhyme as <i>…bility</i>.</li>
<li><b>Hand solution.</b> <code>N TA AT TA J</code> = b-i-l-i-t fixes 5 glyphs. Line 4's long word fits <i>i-n-s-t-ə-b-i-l-i-t</i> exactly, its i–i–i and t–t repeats included. From there the rest followed by checking each guess against every other use of the same glyph: <i>my friends</i>, <i>violent tendencies</i>, <i>secret nobility</i>, <i>chaos is a god</i> (the song has <i>good</i>; see the result box), <i>there's grace in the irony</i>, and <i>masks … gloves on</i>.</li>
<li><b>Checks.</b> I ran the dictionary test against shuffled keys, read the show-through “Hello my name is” line, and confirmed that the struck-out correction fits.</li></ol>
<p class="note">A dead end: the four dot-groups, the corner shapes (L ⌋ ⌉) and the T-shapes (⊢ ⊣) look like a pigpen variant. Pigpen and the Standard Galactic Alphabet (the Minecraft enchanting-table font, which also has ⊣ ⋮ ∷ ∴) were considered. Both are letter substitutions, and letter substitution was ruled out above.</p>

<h2>Files</h2>
<ul class="note">
<li><code>img/r55b2elmrg7i1.jpeg</code> is the original photo, and <code>img/glyphs/</code> holds the per-glyph crops.</li>
<li><code>work/transcription.json</code> is the glyph transcription with component indices. <code>results/transcription.txt</code> is a readable version of the transcription with the reading.</li>
<li><code>work/key.json</code> is the key, <code>work/gloss.json</code> the English reading, and <code>work/decode.py</code> produces <code>results/decoded.json</code>.</li>
<li><code>work/validate.py</code> produces <code>results/validate.json</code> (dictionary test and null). <code>work/crib_figure.py</code> makes the show-through figure.</li>
<li>Solvers: <code>work/azsolve27.c</code> (letters, optional space) and <code>work/azsolveX.c</code> (any single-character alphabet). The phoneme LM is built by <code>work/phon_lm.py</code>. Controls: <code>work/control*.py</code> and <code>work/phon_control.py</code>. Screens: <code>results/screens.json</code>, <code>results/variant_screen.txt</code> and <code>results/language_screen.txt</code>.</li>
<li><code>work/build_report.py</code> builds this page.</li></ul>

<h2>Credits</h2>
<ul>
<li>The cipher, photo and script are by <b>u/Practical_Ad8823</b>: <a href="https://www.reddit.com/r/ciphers/comments/1ykfhtp/custom_symbollanguage_encryption/">https://www.reddit.com/r/ciphers/comments/1ykfhtp/custom_symbollanguage_encryption/</a>.</li>
<li><b>u/fil571</b> got the smudge in line 1 confirmed as not a character. <b>u/MoonMap</b> asked the right question about the dot groups. Nobody in the thread had posted a decipherment as of 2026-12-14.</li>
<li>Archives: Arctic Shift (<a href="https://arctic-shift.photon-reddit.com">arctic-shift.photon-reddit.com</a>) for the post, comments and author history. Pullpush did not yet have the thread.</li>
<li>Tools and data: the n-gram tables and the homophonic-solver design are from Jarl Van Eycke's AZdecrypt (reddit 5-grams, wortschatz language tables). The phonetic dictionary is the CMU Pronouncing Dictionary (<a href="https://github.com/cmusphinx/cmudict">github.com/cmusphinx/cmudict</a>), and the word frequencies and big.txt are Peter Norvig's (<a href="https://norvig.com/ngrams/">norvig.com/ngrams</a>).</li>
<li>Song: “Hush” (feat. Mizz Fish) by kroh, identified by the collection's maintainer from <a href="https://ukutabs.com/k/kroh/hush-feat-mizz-fish/">https://ukutabs.com/k/kroh/hush-feat-mizz-fish/</a>. Lyrics checked against LRCLIB (<a href="https://lrclib.net">lrclib.net</a>, entry 5167968). Release dates are from the Apple Music catalogue.</li>
<li>Decipherment and report: Claude (Anthropic), 2026-12-14.</li></ul>

<script>
const D={json.dumps(data, ensure_ascii=False, separators=(',', ':'))};
const viz=document.getElementById('viz'),tip=document.getElementById('tip');
function labelMode(m){{viz.classList.toggle('nolab',m==='none');viz.querySelectorAll('.bx span').forEach(s=>{{s.textContent=m==='id'?s.dataset.id:s.dataset.snd}});}}
D.tokens.forEach(t=>{{const b=document.createElement('div');b.className='bx'+(t.id==='G'?' div':'')+(t.flag?' '+t.flag:'');
 b.style.left=t.pct[0]+'%';b.style.top=t.pct[1]+'%';b.style.width=t.pct[2]+'%';b.style.height=t.pct[3]+'%';b.dataset.g=t.id;
 const s=document.createElement('span');s.dataset.id=t.flag==='smudge'?'✳':t.id;s.dataset.snd=t.flag==='smudge'?'✳':(t.id==='G'?'␣':t.sound);b.appendChild(s);
 b.addEventListener('mousemove',e=>{{tip.style.display='block';tip.style.left=(e.clientX+14)+'px';tip.style.top=(e.clientY+12)+'px';
  tip.innerHTML=`<b>${{t.line}} #${{t.pos}}</b> glyph <code style="color:#000">${{t.id}}</code>${{t.flag==='smudge'?'':' → /'+t.sound+'/'}}<br>${{t.gloss||''}}`;}});
 b.addEventListener('mouseleave',()=>tip.style.display='none');b.addEventListener('click',()=>hl(t.id));viz.appendChild(b);}});
labelMode('sound');document.querySelectorAll('input[name=lab]').forEach(r=>r.addEventListener('change',()=>labelMode(r.value)));
function hl(g){{document.querySelectorAll('.hl').forEach(e=>e.classList.remove('hl'));if(!g)return;
 document.querySelectorAll(`#viz .bx[data-g="${{g}}"], .tk[data-g="${{g}}"]`).forEach(e=>e.classList.add('hl'));}}
document.getElementById('clr').onclick=()=>hl(null);
document.querySelectorAll('tr[data-g]').forEach(r=>{{r.style.cursor='pointer';r.addEventListener('click',()=>{{hl(r.dataset.g);document.getElementById('viz-h').scrollIntoView({{behavior:'smooth'}});}});}});
// ---- decoder
const PRON={{}};for(const [w,p] of Object.entries(D.dict)){{const ph=p.split(' ').map(x=>x.replace(/[0-9]/g,''));(PRON[ph.length]=PRON[ph.length]||[]).push([w,ph]);}}
function gi(g,h){{return D.rep[g]?`<img src="${{D.rep[g]}}" style="height:${{h||34}}px" title="${{g}}">`:`<span class="ph">${{g}}</span>`;}}
function cands(word){{const L=PRON[word.length]||[];const out=[];for(const [w,ph] of L){{let ok=true;for(let i=0;i<word.length;i++){{const k=D.key[word[i]];if(!k||!k.arpa.includes(ph[i])){{ok=false;break;}}}}if(ok)out.push(w);if(out.length>=4)break;}}return out;}}
function decode(){{const txt=document.getElementById('din').value.trim();let h='';
 for(const line of txt.split('/')){{const toks=line.trim().split(/\\s+/).filter(x=>x);let words=[],cur=[];
  for(const t of toks.concat(['G'])){{if(t==='G'){{if(cur.length)words.push(cur);cur=[];}}else cur.push(t);}}
  h+='<div>';for(const w of words){{const snd=w.map(g=>D.key[g]?D.key[g].sound:'?').join('');const c=cands(w);
   h+=`<span class="ow"><span class="gl">${{w.map(g=>gi(g)).join('')}}</span><small>/${{snd}}/</small><em>${{c.length?c.join(', '):'—'}}</em></span>`;}}
  h+='</div>';}}document.getElementById('dout').innerHTML=h;}}
document.getElementById('dbtn').onclick=decode;
document.getElementById('dload').onclick=()=>{{const lines={{}};D.tokens.forEach(t=>{{if(t.flag===''||t.flag==='ins'){{const k=t.line==='L1c'?'L1':t.line;(lines[k]=lines[k]||[]).push(t.id);}}}});
 document.getElementById('din').value=['L1','L2','L3','L4','L5','L6'].map(k=>lines[k].join(' ')).join(' /\\n');decode();}};
// ---- encoder
function encode(){{const words=document.getElementById('ein').value.toLowerCase().match(/[a-z']+/g)||[];let h='';
 const div=gi('G',34);
 words.forEach((w,i)=>{{const p=D.dict[w];let g='';
  if(!p)g=`<span class="ph">?${{w}}</span>`;else{{for(let ph of p.split(' ')){{if(!ph.startsWith('AH'))ph=ph.replace(/[0-9]/g,'');const m=D.a2g[ph]||D.a2g[ph.replace(/[0-9]/g,'')];
   if(m)g+=m.split(' ').map(x=>gi(x)).join('');else g+=`<span class="ph">${{ph.replace(/[0-9]/g,'')}}</span>`;}}}}
  h+=`<span class="ow"><span class="gl">${{g}}</span><small>${{w}}</small></span>`;if(i<words.length-1)h+=`<span class="ow"><span class="gl">${{div}}</span><small>␣</small></span>`;}});
 document.getElementById('eout').innerHTML=h;}}
document.getElementById('ebtn').onclick=encode;document.getElementById('dload').click();encode();
</script>
</body></html>
'''
open(P('index.html'), 'w', encoding='utf-8').write(page)
print('index.html', os.path.getsize(P('index.html')))
