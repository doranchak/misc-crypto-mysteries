# Builds ../index.html for r/codes 6l7qkf ("Attempt to crack this quick coded message I made up").
# Run from the report folder:  /opt/homebrew/bin/python3.11 work/build_report.py
import json, html, urllib.parse

W, H = 2448, 3264          # original photo size (px); boxes below are in these units
BOXES = {x['id']: x['box'] for x in json.load(open('work/items.json'))}

# id, script, language (Google code), text as written (Unicode), romanisation, English, confidence, note
ITEMS = [
 ("zorte", "Latin", "Basque", "eu", "zorte on", "zorte on", "good luck", "high",
  "Google Translate eu→en gives exactly “good luck”."),
 ("ka1", "Georgian (Mkhedruli)", "Georgian", "ka", "ჩუმად", "chumad", "quietly / in silence", "medium",
  "First two letters ჩ უ are clear; the last three are loose (two look like a Latin D). ჩუმად is the only 5-letter ჩუ‑ word among Google's Georgian for 126 on-theme words (“silent”, “quietly”)."),
 ("runes_tr", "Runic (medieval futhork)", "English", "", "ᛆᚵᛆᛁᚿ", "A G A I N", "again", "high",
  "English spelled letter by letter in medieval runes: ᛆ a, ᚵ g (ᚴ with a dot), ᛆ a, ᛁ i, ᚿ n. The drawn shapes match a standard runic font stroke for stroke."),
 ("alt", "Latin", "uncertain", "", "Alt", "alt", "everything? / old? / bottom?", "low",
  "Too short to place: Norwegian/Danish “alt” = everything, German “alt” = old, Turkish “alt” = bottom, Romanian “alt” = other, Catalan “alt” = tall."),
 ("greek", "Greek", "Greek", "el", "ταλαιπωρία", "talaipōría", "suffering, hardship", "high",
  "Google Translate el→en: “suffering”."),
 ("hebrew", "Hebrew (pointed)", "Hebrew", "iw", "כְּאֵב", "ke'ev", "pain", "high",
  "Read right to left: כְּ (kaf with dagesh and shva), אֵ (alef with tsere), ב. The writer copied the vowel points too."),
 ("russian", "Cyrillic", "Russian", "ru", "Не достаточно жесткий", "ne dostatochno zhestkiy", "not tough enough (not hard enough)", "high",
  "Google Translate ru→en: “Not tough enough”. Standard spelling is one word, недостаточно."),
 ("ka2", "Georgian (Mkhedruli)", "Georgian", "ka", "მამა", "mama", "father", "medium",
  "Pattern X‑Y‑X‑Y with X = მ (the ∂-shaped letter) and Y = ა. In Georgian “mama” means father."),
 ("latin1", "Latin (large capitals)", "Latin", "la", "ORA PRO NOBIS LUCIFER", "ora pro nobis Lucifer", "pray for us, Lucifer", "high",
  "Liturgical formula with Lucifer in place of a saint. It is also the title of a 2014 song by the Polish band Behemoth (album <i>The Satanist</i>)."),
 ("swedish", "Latin", "Swedish", "sv", "Vånda", "vånda", "agony, anguish", "high",
  "Google Translate sv→en: “Agony”."),
 ("lao", "Lao", "Lao", "lo", "ໃຈ", "chai", "heart / mind", "medium",
  "Matched by shape: ໃ (curl on top, long descender) + ຈ (loop and arch). Google gives ໃຈ for “mind”; the Thai cognate ใจ looks the same. Sinhala ද ල and Malayalam ദ ല were compared and fit worse. The small tick under the first letter is unexplained."),
 ("polish", "Latin", "Polish", "pl", "Potwór", "potwór", "monster", "high",
  "Google Translate pl→en: “Monster”."),
 ("runes_bl", "Runic (medieval futhork)", "English", "", "ᚠᛆᛁᛚᚱᛂ", "F A I L R E", "failure (the U is missing)", "high",
  "ᚠ f, ᛆ a, ᛁ i, ᛚ l, ᚱ r, ᛂ e (a dotted ᛁ; the dot is drawn as a short dash). FAILURE with the ᚢ (u) left out."),
 ("kazakh", "Cyrillic", "Kazakh", "kk", "Өлім", "ölim", "death", "high",
  "Kazakh-only letters Ө and і. Google Translate kk→en: “Death”."),
 ("haitian", "Latin", "Haitian Creole", "ht", "byen fè", "byen fè", "well done", "high",
  "The b is written like a 6. Google Translate ht→en: “well done”."),
 ("tamil", "Tamil", "Tamil", "ta", "யாடட் / வி நீ ன் / ஏ", "yāṭaṭ / vi nī ṉ / ē", "not read", "low",
  "Letters are clearly Tamil (ய, ா, ட, ட், வி, நீ?, ன், ஏ?) but no reading gives a word. Line 2 probably contains நீ “you”; ஏ with ன் would be ஏன் “why”. See <a href=\"#open\">What is still open</a>."),
 ("corsican", "Latin", "Corsican", "co", "Ma chì unu", "ma chì unu", "but what one", "high",
  "Google Translate en→co of “but what one” returns exactly “Ma chì unu” (accent included)."),
 ("hmong", "Latin (Hmong RPA)", "Hmong", "hmn", "tab sis va cos ca suem toj tang [struck out] nkaus", "", "but … (all / completely)", "low",
  "“tab sis” = but; “tag nkaus” = all, completely. The middle does not parse as standard Hmong, probably mis-copied. Google's machine guess for the whole line is “but why can't you read the whole thing”."),
 ("latin2", "Latin", "Latin", "la", "Lucifer capta est mihi", "Lucifer capta est mihi", "Lucifer has taken me (machine Latin)", "medium",
  "Literally “Lucifer [feminine] has been captured for/by me”. Ungrammatical, typical of machine Latin. Google now reads it as “Lucifer was taken for me”. Commenter u/Mindraker teased the Latin."),
]

RUNES = [  # medieval (Latin-alphabet) runes as used by common online converters; the two words use the marked ones
 ("a","ᛆ"),("b","ᛒ"),("c","ᛍ"),("d","ᛑ"),("e","ᛂ"),("f","ᚠ"),("g","ᚵ"),("h","ᚼ"),("i","ᛁ"),("j","ᛁ"),
 ("k","ᚴ"),("l","ᛚ"),("m","ᛘ"),("n","ᚿ"),("o","ᚮ"),("p","ᛔ"),("q","ᚴ"),("r","ᚱ"),("s","ᛋ"),("t","ᛐ"),
 ("u","ᚢ"),("v","ᚡ"),("w","ᚡ"),("x","ᛪ"),("y","ᛦ"),("z","ᛎ"),("æ","ᛅ"),("ø","ᚯ"),("þ","ᚦ"),
]
USED = set("agilnfre")

COMMENTS = [
 ("painfulfate666", "2017-07-04 15:33 UTC", "post", "Attempt to crack this quick coded message I made up", "(image post)"),
 ("haveaseatplz", "2017-07-04 16:10 UTC", "djrqek9", "It seems you've used over 5 different alphabets", ""),
 ("atwoodjer", "2017-07-04 18:33 UTC", "djrxiu0", "isn't this just different languages?", ""),
 ("Mindraker", "2017-07-04 19:20 UTC", "djrzv6b", "Yeah, like Latin, for one. Apparently some school counselor doesn't doesn't know how to conjugate \"esse\".", "reply to atwoodjer"),
 ("painfulfate666", "2017-07-06 21:43 UTC", "djvhfxa", "Yeah but it's harder than just translating them", "OP, reply to atwoodjer"),
]

def gt(it):
    code, text = it[3], it[4]
    if not code: return ""
    q = text.replace(" / ", " ").replace("[struck out] ", "")
    return "https://translate.google.com/?" + urllib.parse.urlencode({"sl": code, "tl": "en", "text": q, "op": "translate"})

e = html.escape
conf_col = {"high": "#1b7a3a", "medium": "#b26a00", "low": "#b3261e"}

rows = []
for n, it in enumerate(ITEMS, 1):
    iid, script, lang, code, text, rom, en, conf, note = it
    link = gt(it)
    rows.append(f"""<tr id="row-{iid}" data-id="{iid}">
<td class="num">{n}</td><td><img class="crop" src="img/item{n:02d}.jpg" alt="crop of item {n}" loading="lazy"></td>
<td><span class="tx">{e(text)}</span>{'<br><span class="small">'+e(rom)+'</span>' if rom and rom!=text else ''}</td>
<td>{e(lang)}<br><span class="small">{e(script)}</span></td>
<td><b>{e(en)}</b></td>
<td><span class="conf" style="background:{conf_col[conf]}">{conf}</span></td>
<td class="small">{note}{' <a href="'+e(link)+'" target="_blank" rel="noopener">[Google&nbsp;Translate]</a>' if link else ''}</td></tr>""")

hot = []
for n, it in enumerate(ITEMS, 1):
    x0, y0, x1, y1 = BOXES[it[0]]
    hot.append(f'<div class="wb" data-id="{it[0]}" style="left:{100*x0/W:.2f}%;top:{100*y0/H:.2f}%;width:{100*(x1-x0)/W:.2f}%;height:{100*(y1-y0)/H:.2f}%"><span class="lab">{n}. {e(it[6])}</span></div>')

keycells = "".join(f'<div class="kcell{" used" if l in USED else ""}"><div class="kr">{r}</div><div class="kl">{l}</div><div class="small">U+{ord(r):04X}</div></div>' for l, r in RUNES)
info = {it[0]: {"n": i+1, "text": it[4], "lang": it[2], "script": it[1], "en": it[6], "conf": it[7]} for i, it in enumerate(ITEMS)}
comments = "".join(f'<tr><td>u/{e(a)}</td><td class="small">{e(t)}</td><td class="mono small">{e(cid)}</td><td>{e(b)}</td><td class="small">{e(x)}</td></tr>' for a, t, cid, b, x in COMMENTS)

gloss_order = " · ".join(f"{e(it[6])}" for it in ITEMS)

page = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>"Attempt to crack this quick coded message I made up": a drawing in 15 languages and 8 scripts (r/codes 6l7qkf)</title>
<style>
  :root {{ --ink:#1d2433; --mute:#5b6475; --line:#d9dee8; --blue:#1f4fc0; --green:#1b7a3a; --bg:#fbfaf7; --card:#fff; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font:16px/1.55 -apple-system, BlinkMacSystemFont, "Segoe UI", Helvetica, Arial, sans-serif; color:var(--ink); background:var(--bg); }}
  main {{ max-width: 1120px; margin: 0 auto; padding: 24px 20px 80px; }}
  h1 {{ font-size: 1.65rem; line-height:1.25; margin: 0.2em 0 0.3em; }}
  h2 {{ font-size: 1.3rem; margin: 2.2em 0 0.6em; padding-top: 0.4em; border-top: 1px solid var(--line); }}
  h3 {{ font-size: 1.05rem; margin: 1.4em 0 0.4em; }}
  a {{ color: #1a55b5; }}
  .sub {{ color: var(--mute); margin: 0 0 1em; }}
  .verdict {{ background: #eef8f0; border: 1px solid #b9dcc3; border-left: 6px solid var(--green); border-radius: 8px; padding: 14px 18px; margin: 18px 0; }}
  .verdict b.tag {{ display:inline-block; background:var(--green); color:#fff; padding:1px 8px; border-radius:4px; font-size:0.85rem; letter-spacing:0.03em; margin-right:6px; }}
  .plain {{ font-family: Georgia, "Times New Roman", serif; font-size: 1.05rem; background:#fff; border:1px solid var(--line); border-radius:6px; padding: 10px 14px; margin: 10px 0 0; }}
  nav.toc {{ background: var(--card); border:1px solid var(--line); border-radius:8px; padding: 10px 18px; }}
  nav.toc ol {{ margin: 6px 0; padding-left: 1.3em; columns: 2; column-gap: 32px; }}
  nav.toc li {{ margin: 2px 0; break-inside: avoid; }}
  figure {{ margin: 14px 0; }}
  figure img {{ max-width: 100%; border: 1px solid var(--line); border-radius: 6px; background:#fff; }}
  figcaption {{ color: var(--mute); font-size: 0.9rem; margin-top: 4px; }}
  table {{ border-collapse: collapse; width: 100%; margin: 10px 0; background: var(--card); font-size: 0.95rem; }}
  th, td {{ border: 1px solid var(--line); padding: 6px 9px; text-align: left; vertical-align: middle; }}
  th {{ background: #f1f3f7; }}
  td.num {{ text-align: right; font-variant-numeric: tabular-nums; }}
  tr.sel td {{ background: #fff6d6; }}
  img.crop {{ max-width: 190px; max-height: 110px; border:1px solid var(--line); border-radius:4px; display:block; }}
  .tx {{ font-size: 1.15rem; }}
  .conf {{ color:#fff; font-size: 0.78rem; padding: 1px 7px; border-radius: 4px; }}
  blockquote {{ margin: 10px 0; padding: 8px 14px; border-left: 4px solid #c9d3e6; background: #f5f7fb; border-radius: 0 6px 6px 0; }}
  .two {{ display:grid; grid-template-columns: 1fr 1fr; gap: 16px; align-items: start; }}
  .tool {{ background: var(--card); border: 1px solid var(--line); border-radius: 8px; padding: 12px 14px; }}
  .tool textarea, .tool input {{ width:100%; font: 1.05rem ui-monospace, Menlo, monospace; padding:6px 8px; border:1px solid #b8c2d6; border-radius:5px; }}
  .tool .out {{ font-size: 1.6rem; min-height: 1.6em; word-break: break-all; padding: 6px 2px; }}
  .controls {{ display:flex; flex-wrap: wrap; gap: 8px 14px; align-items: center; margin: 6px 0; font-size: 0.92rem; }}
  .controls button {{ font: inherit; padding: 4px 9px; border:1px solid #b8c2d6; border-radius: 5px; background:#fff; cursor:pointer; }}
  .controls button.on {{ background: var(--blue); color:#fff; border-color: var(--blue); }}
  code, .mono {{ font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 0.92em; }}
  .small {{ font-size: 0.86rem; color: var(--mute); }}
  #ovWrap {{ position: relative; display:inline-block; max-width:100%; }}
  #ovWrap img {{ display:block; max-width:100%; border:1px solid var(--line); border-radius:6px; }}
  .wb {{ position:absolute; border: 2px solid rgba(31,79,192,0.35); border-radius: 3px; cursor: pointer; }}
  .wb:hover, .wb.sel {{ border-color: #e65100; background: rgba(255,193,7,0.20); }}
  .wb .lab {{ display:none; position:absolute; left:50%; top:100%; transform: translate(-50%, 1px); white-space:nowrap;
             font: 700 12px/1.15 -apple-system, Helvetica, Arial, sans-serif; color:#fff; background: rgba(27,122,58,0.94); padding: 1px 5px; border-radius: 3px; pointer-events:none; z-index: 3; }}
  #ovWrap.labels .wb .lab, .wb:hover .lab, .wb.sel .lab {{ display:block; }}
  .ovgrid {{ display:grid; grid-template-columns: minmax(0,1.25fr) minmax(0,1fr); gap: 18px; align-items:start; }}
  #ovInfo {{ position: sticky; top: 10px; }}
  #ovInfo .big {{ font-size: 1.6rem; margin: 4px 0; }}
  .keygrid {{ display:grid; grid-template-columns: repeat(auto-fill, minmax(84px, 1fr)); gap: 6px; }}
  .kcell {{ background:#fff; border:1px solid var(--line); border-radius:6px; padding: 4px; text-align:center; }}
  .kcell.used {{ border-color:#1b7a3a; background:#eef8f0; }}
  .kcell .kr {{ font-size: 1.8rem; line-height: 1.2; }}
  .kcell .kl {{ font-weight: 700; }}
  .runepad button {{ font-size: 1.4rem; min-width: 2.2em; }}
  @media (max-width: 800px) {{ .two, .ovgrid {{ grid-template-columns: 1fr; }} nav.toc ol {{ columns: 1; }} }}
</style>
</head>
<body>
<main>
<h1>“Attempt to crack this quick coded message I made up”</h1>
<p class="sub">r/codes post <a href="https://www.reddit.com/r/codes/comments/6l7qkf/attempt_to_crack_this_quick_coded_message_i_made/">6l7qkf</a> by u/painfulfate666, 4 July 2017. Pencil drawing of a hanged, gagged figure with a pentagram, surrounded by words. Report written December 2026.</p>

<div class="verdict"><b class="tag">SOLVED</b> <b>Not a cipher: the “code” is translation.</b> The 19 word groups are short English words and phrases translated into 14 other languages, almost certainly with Google Translate: every language is one Google offered in 2017, and the Corsican matches Google's output down to the accent. Two English words (AGAIN, FAILURE) are simply written in medieval runes. That makes 8 scripts in all: Latin, Georgian, Greek, Hebrew, Cyrillic, Lao, Tamil and runic.
Sixteen items read with high or medium confidence. The Tamil group, the middle of the Hmong line and the one-word “Alt” are only partly read.
<div class="plain">good luck · quietly · AGAIN · (Alt) · suffering · pain · not tough enough · father · pray for us, Lucifer · agony · heart/mind · monster · FAILURE · death · well done · (Tamil, unread) · but what one · but … all · Lucifer has taken me</div>
<p class="small" style="margin:8px 0 0">Reading order above is top to bottom, left to right. The words circle the drawing like captions; no other order made a sentence, and their initials spell nothing.</p>
</div>

<nav class="toc"><b>Contents</b>
<ol>
<li><a href="#viewer">Interactive photo (click any word)</a></li>
<li><a href="#table">Transcription and translation table</a></li>
<li><a href="#runes">The two rune words (full rune key)</a></li>
<li><a href="#tools">Rune encoder / decoder</a></li>
<li><a href="#scripts">How the harder scripts were identified</a></li>
<li><a href="#hidden">Is there a second layer?</a></li>
<li><a href="#open">What is still open</a></li>
<li><a href="#thread">The Reddit thread</a></li>
<li><a href="#sources">Sources and credits</a></li>
</ol></nav>

<h2 id="viewer">1. Interactive photo</h2>
<p>Each box is one word group. Hover or click a box (or a table row) to see its reading. <span class="controls" style="display:inline-flex"><button id="labBtn">show all labels</button></span></p>
<div class="ovgrid">
<div id="ovWrap"><img src="img/page.jpg" alt="Pencil drawing of a hanged, gagged figure with a pentagram on its chest, surrounded by words in many alphabets">
{''.join(hot)}
</div>
<div id="ovInfo" class="tool"><div class="small">Click a word on the photo.</div></div>
</div>

<h2 id="table">2. Transcription and translation table</h2>
<p class="small">Confidence: <b>high</b> means the reading is unambiguous and a Google round trip confirms it; <b>medium</b> means it was matched by letter shape, or the handwriting is loose; <b>low</b> means it is unread or ambiguous. Google Translate links open the item as written.</p>
<table id="itab">
<tr><th>#</th><th>On the page</th><th>Text</th><th>Language / script</th><th>English</th><th>Conf.</th><th>Notes</th></tr>
{''.join(rows)}
</table>

<h2 id="runes">3. The two rune words</h2>
<p>Both rune groups are English written in the <b>medieval futhork</b>, the runes many online “English to runes” converters use. It has a separate rune for every Latin letter: dotted runes give e (ᛂ = dotted ᛁ), g (ᚵ = dotted ᚴ) and d (ᛑ = dotted ᛐ). The writer drew them as in a standard runic font, stroke for stroke. In the top word ᚵ keeps its dot; in the bottom word the dot of ᛂ became a short dash.</p>
<div class="two">
<figure><img src="img/runes_tr_zoom.png" alt="top right rune group, enlarged"><figcaption>Top right, as drawn: ᛆ ᚵ ᛆ ᛁ ᚿ = <b>AGAIN</b></figcaption></figure>
<figure><img src="img/runes_bl_zoom.png" alt="bottom left rune group, enlarged"><figcaption>Bottom left, as drawn: ᚠ ᛆ ᛁ ᛚ ᚱ ᛂ = <b>FAIL(U)RE</b>; the ᚢ (u) is missing</figcaption></figure>
</div>
<figure><img src="img/runes_reference.png" alt="AGAIN and FAILURE typeset in medieval runes (Apple Symbols font)"><figcaption>The same words typeset in medieval runes (font: Apple Symbols).</figcaption></figure>
<h3>Full rune key (Latin letter → medieval rune)</h3>
<p class="small">Green cells are the letters that occur in the two words. j/w/q share runes with i/v/k, as in most converters.</p>
<div class="keygrid">{keycells}</div>

<h2 id="tools">4. Rune encoder / decoder</h2>
<div class="two">
<div class="tool"><b>English → medieval runes</b>
<input id="encIn" value="again failure" aria-label="text to encode">
<div class="out" id="encOut"></div></div>
<div class="tool"><b>Runes → English</b> (type, paste, or click the keypad)
<input id="decIn" value="ᛆᚵᛆᛁᚿ ᚠᛆᛁᛚᚱᛂ" aria-label="runes to decode">
<div class="controls runepad" id="pad"></div>
<div class="out" id="decOut"></div></div>
</div>
<p class="small">The decoder also accepts look-alike runes from other rows, for example ᚾ for n, ᛅ for a and ᛏ for t.</p>

<h2 id="scripts">5. How the harder scripts were identified</h2>
<h3>Lao ໃຈ, not Sinhala or Malayalam</h3>
<p>The two-letter word to the right of the head looks Indic at first glance. Rendered next to it, Lao ໃ (top curl, long descender with a foot) and ຈ (loop, then an arch) fit better than Sinhala ද ල or Malayalam ദ ല. ໃຈ is also what Google gives for “mind” (and it is the Lao word for heart, as in many compounds).</p>
<div class="two">
<figure><img src="img/item11.jpg" alt="the Lao word as drawn"><figcaption>As drawn</figcaption></figure>
<figure><img src="img/lao_reference.png" alt="Lao, Thai, Sinhala and Malayalam candidates typeset"><figcaption>Candidates typeset</figcaption></figure>
</div>
<h3>Georgian ჩუმად and მამა</h3>
<p>Both words use Georgian Mkhedruli. In the second word, ∂‑shaped მ and open ა alternate, which gives მამა (father). The first word starts with a clear ჩ and უ. Among Google's Georgian for 126 words on the drawing's themes (silence, death, pain, family, hell…), the only 5-letter word starting ჩუ is ჩუმად, “quietly / in silence”. Its last three letters are drawn loosely.</p>
<figure><img src="img/georgian_reference.png" alt="ჩუმად and მამა typeset" style="max-width:560px"></figure>
<h3>Hebrew with vowel points</h3>
<p>כְּאֵב (ke'ev, “pain”) is written right to left, with its niqqud (the dagesh, shva and tsere marks) carefully copied. Google Translate shows the word without points, so the writer probably took it from a dictionary or a site that shows vowels.</p>

<h2 id="hidden">6. Is there a second layer?</h2>
<p>OP replied to “isn't this just different languages?” with “Yeah but it's harder than just translating them”. I checked the obvious extra layers:</p>
<ul>
<li>Initial letters of the written words in reading order: z ჩ ᛆ A τ כ Н მ O V ໃ P ᚠ Ө b ய M t L. Nothing.</li>
<li>Initial letters of the English glosses: G Q A (E/O) S P N F P A H/M M F D W ? B B L. Nothing.</li>
<li>Reading the glosses clockwise around the figure, or by column, gives no sentence. Several items are sentence fragments (“but what one”, “but … all”, “not tough enough”), so the source may have been a few phrases chopped into single translations.</li>
</ul>
<p>Most likely “harder than translating” only means a reader first has to recognise each language and script, and transliterate the two English words from runes, before any translator will help. That is what this report does.</p>

<h2 id="open">7. What is still open</h2>
<ul>
<li><b>Tamil (item 16).</b> Three lines: ய ா ட ட் / வி நீ(?) ன் / ஏ(?). The letters are certain Tamil, but no reading gives a word or phrase. It may contain நீ “you” and ஏன் “why”. A Tamil reader would settle it quickly.</li>
<li><b>Hmong (item 18).</b> “tab sis … tag nkaus” = “but … all/completely” frames the line, but “va cos ca suem toj” is not standard Hmong RPA. The writer may have dropped tone letters while copying. One word near the end is struck out.</li>
<li><b>“Alt” (item 4).</b> One word, many candidate languages.</li>
<li><b>The tick under the Lao word</b> and the struck-out Hmong word.</li>
</ul>

<h2 id="thread">8. The Reddit thread</h2>
<p>The post (image only, score 0) was recovered from the Arctic Shift and PullPush archives. All four comments:</p>
<table><tr><th>User</th><th>When</th><th>Id</th><th>Text</th><th></th></tr>{comments}</table>

<h2 id="sources">9. Sources and credits</h2>
<ul>
<li>Post: <a href="https://www.reddit.com/r/codes/comments/6l7qkf/attempt_to_crack_this_quick_coded_message_i_made/">reddit.com/r/codes/comments/6l7qkf</a>, by <b>u/painfulfate666</b> (author of the drawing and the “code”).</li>
<li>Image: <a href="https://i.redd.it/6b925hnjhl7z.jpg">i.redd.it/6b925hnjhl7z.jpg</a> (2448×3264, still live; copy in <code>src/</code>).</li>
<li>Archive copies: <a href="https://undelete.pullpush.io/r/codes/comments/6l7qkf/?show=all&amp;sort=top">undelete.pullpush.io</a>, <a href="https://arctic-shift.photon-reddit.com/api/comments/search?link_id=6l7qkf&amp;limit=100">Arctic Shift API</a> (raw JSON in <code>src/</code>).</li>
<li>Commenters: <b>u/haveaseatplz</b> (“over 5 different alphabets”), <b>u/atwoodjer</b> (“just different languages”), <b>u/Mindraker</b> (spotted the Latin).</li>
<li>Translations checked with Google Translate (translate.googleapis.com), December 2026. Fonts used for script comparison: Apple Symbols (runic), Lao/Sinhala/Malayalam/Tamil Sangam MN, SF Georgian (macOS).</li>
<li>Context for item 9: Behemoth, “Ora Pro Nobis Lucifer”, <i>The Satanist</i> (2014).</li>
</ul>
<p class="small">Files: <code>src/</code> post image and archive JSON · <code>img/</code> page and item crops, reference strips · <code>work/</code> crop boxes (<code>items.json</code>), crop script, this builder, zooms and script charts used for identification.</p>
</main>
<script>
const INFO = {json.dumps(info, ensure_ascii=False)};
const RUNES = {json.dumps(RUNES, ensure_ascii=False)};
const wrap = document.getElementById('ovWrap'), box = document.getElementById('ovInfo');
function pick(id, scroll) {{
  document.querySelectorAll('.wb').forEach(b => b.classList.toggle('sel', b.dataset.id === id));
  document.querySelectorAll('#itab tr[data-id]').forEach(r => r.classList.toggle('sel', r.dataset.id === id));
  const it = INFO[id];
  box.innerHTML = `<div class="small">Item ${{it.n}} · ${{it.lang}} · ${{it.script}} · confidence ${{it.conf}}</div>
    <img src="img/item${{String(it.n).padStart(2,'0')}}.jpg" alt="" style="max-width:100%;border:1px solid #d9dee8;border-radius:4px;margin:6px 0">
    <div class="big">${{it.text}}</div><div><b>${{it.en}}</b></div>
    <div class="small"><a href="#row-${{id}}">details in table</a></div>`;
  if (scroll) document.getElementById('row-' + id).scrollIntoView({{behavior:'smooth', block:'center'}});
}}
document.querySelectorAll('.wb').forEach(b => b.addEventListener('click', () => pick(b.dataset.id)));
document.querySelectorAll('#itab tr[data-id]').forEach(r => r.addEventListener('click', () => {{ pick(r.dataset.id); document.getElementById('viewer').scrollIntoView({{behavior:'smooth'}}); }}));
document.getElementById('labBtn').addEventListener('click', e => {{ wrap.classList.toggle('labels'); e.target.classList.toggle('on'); }});
const enc = {{}}; RUNES.forEach(([l, r]) => {{ if (!(l in enc)) enc[l] = r; }});
const dec = {{}}; RUNES.forEach(([l, r]) => {{ if (!(r in dec)) dec[r] = l; }});
Object.assign(dec, {{'ᚾ':'n','ᛅ':'a','ᛏ':'t','ᚨ':'a','ᛖ':'e','ᚷ':'g','ᛞ':'d','ᛊ':'s','ᛗ':'m','ᛟ':'o','ᚲ':'k','ᚺ':'h','ᛃ':'j','ᚹ':'w','ᛈ':'p','ᛉ':'z','ᚭ':'o','ᚬ':'o'}});
function encode() {{ document.getElementById('encOut').textContent = [...document.getElementById('encIn').value.toLowerCase()].map(c => enc[c] || c).join(''); }}
function decode() {{ document.getElementById('decOut').textContent = [...document.getElementById('decIn').value].map(c => dec[c] || c).join('').toUpperCase(); }}
document.getElementById('encIn').addEventListener('input', encode);
document.getElementById('decIn').addEventListener('input', decode);
const pad = document.getElementById('pad');
[...new Set(RUNES.map(x => x[1]))].concat([' ', '⌫']).forEach(r => {{
  const b = document.createElement('button'); b.textContent = r === ' ' ? '␣' : r; b.title = dec[r] || (r === ' ' ? 'space' : 'delete');
  b.onclick = () => {{ const i = document.getElementById('decIn'); i.value = r === '⌫' ? [...i.value].slice(0, -1).join('') : i.value + r; decode(); }};
  pad.appendChild(b);
}});
encode(); decode(); pick('runes_tr');
</script>
</body>
</html>
"""
open('index.html', 'w').write(page)
print('wrote index.html', len(page))
