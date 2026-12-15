"""Build index.html for the five Bible-reference ads (Morning Post 1887-88)."""
import json, os, re, sys, html
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bible import load, verse, nverses, NAMES, CODES, HERE
ROOT = os.path.join(HERE, "..")
D = json.load(open(os.path.join(ROOT, "data", "refs.json")))
SR = json.load(open(os.path.join(ROOT, "data", "stats_refs.json")))
SP = json.load(open(os.path.join(ROOT, "data", "stats_pilcrow.json")))
EX = json.load(open(os.path.join(ROOT, "results", "extraction.json")))
B = load("KJV")
E = html.escape
BI = {c: i for i, c in enumerate(CODES)}

# ---------------- ad texts: as printed / emended ----------------
EMEND = {
 "1": [("lI. Cor.", "II. Cor."), ("chap. xivii.", "chap. xlvii.")],
 "2": [],
 "3": [("Gen. lix., 10", "Gen. xlix., 10")],
 "4": [("ix., 22.", "lx., 22."), ("Gsl. iv., 30", "Gal. iv., 30"), ("5, Thess., ii., 8", "5. II. Thess., ii., 8"),
       ("Job xxxvi., 15-37", "Job xxxiv., 15-37"), ("ii., 21-23; xi.,6-8, 28-31", "li., 21-23; xl., 6-8, 28-31")],
 "5": [("1st Cor., 27-29", "1st Cor., xv., 27-29")],
}
AD_TEXT = {}
for k, a in D["ads"].items():
    t = a["text"]; e = t
    for x, y in EMEND[k]:
        assert x in e, (k, x)
        e = e.replace(x, y)
    AD_TEXT[k] = {"printed": t, "emended": e}

# ---------------- homophonic results ----------------
def homo_rows():
    d = os.path.join(ROOT, "results", "homophonic"); rows = []
    for base in ["ad4", "ad3_4", "all5"]:
        for suf, kind in [("", "real"), ("_rev", "real, reversed"), ("_ctl0", "control 1"), ("_ctl1", "control 2"), ("_ctl2", "control 3")]:
            lg = open(os.path.join(d, base + suf + ".log")).read()
            L, S = re.search(r"L=(\d+) S=(\d+)", lg).groups()
            m = re.search(r"RANK 0 restart \d+ score ([\d.]+) acc ([-\d.]+)", lg)
            rows.append((base, kind, int(L), int(S), float(m.group(1)), float(m.group(2))))
    return rows
HR = homo_rows()

# ---------------- reference table ----------------
def label(r):
    n = NAMES[BI[r["book"]]]
    if r.get("ch2"): return f"{n} {r['ch']}–{r['ch2']}"
    s = f"{n} {r['ch']}"
    if r["vs"]:
        s += ":" + ", ".join(f"{x[0]}–{x[1]}" if isinstance(x, list) else str(x) for x in r["vs"])
    return s
def vt(t):
    pil = "¶" in t
    t = E(re.sub(r"¶\s*", "", t))
    return ('<span class="pil" title="paragraph mark in the KJV">¶</span> ' if pil else "") + t
def ref_rows(ad):
    out = []
    for i, r in enumerate([r for r in D["refs"] if r["ad"] == ad]):
        if r["book"] is None:
            out.append(f'<tr class="unk"><td class="mono">{E(r["raw"])}</td><td>—</td><td class="small">{E(r["note"])}</td></tr>')
            continue
        bk = r["book"]; cells = []
        if r.get("ch2"):
            cells.append(f'<div class="muted small">whole chapters {r["ch"]}–{r["ch2"]}; first verse of ch. {r["ch"]}:</div>'
                         f'<div class="vv"><span class="vn">{r["ch"]}:1</span> {vt(B[bk][r["ch"]-1][0])}</div>')
        elif r["vs"] is None:
            nv = nverses(B, bk, r["ch"])
            cells.append(f'<div class="muted small">whole chapter ({nv} verses); verse 1:</div>'
                         f'<div class="vv"><span class="vn">{r["ch"]}:1</span> {vt(B[bk][r["ch"]-1][0])}</div>')
        else:
            seen = []
            for x in r["vs"]:
                a, b = (x if isinstance(x, list) else (x, x))
                for v in range(a, b + 1):
                    if (v in seen):
                        cells.append(f'<div class="vv rep"><span class="vn">{r["ch"]}:{v}</span> <span class="muted">(again)</span></div>'); continue
                    seen.append(v)
                    t = verse(B, bk, r["ch"], v)
                    cells.append(f'<div class="vv"><span class="vn">{r["ch"]}:{v}</span> {vt(t) if t else "<b class=bad>no such verse</b>"}</div>')
        note = E(r["note"])
        if note.startswith("EMEND:"): note = '<span class="em">emended</span> ' + note[6:]
        out.append(f'<tr><td class="mono">{E(r["raw"])}</td><td><b>{E(label(r))}</b><div class="small muted">{note}</div></td><td>{"".join(cells)}</td></tr>')
    return "\n".join(out)

# ---------------- ad images + transcription ----------------
AD_META = {
 "1": ("Agony-Bible-1.png", "GROWING", "?", "lI. Cor. = II. Cor.; “chap. xivii.” is no Roman numeral: xlvii (47) (Epikouros), not xvi; the free text (“The Aze full”, “The Hitchors”) is private and unexplained."),
 "2": ("Agony-Bible-2.png", "—", "—", "“goog” = good (typesetting slip). The quotation is 1 Samuel 3:18."),
 "3": ("Agony-Bible-3.png", "STAR", "“1. The Book” (?)", "“Gen. lix.” (59) cannot be right: Genesis has 50 chapters. Ad 4 cites the same verse as “Gen. xlix., 10”. “1xvi” = lxvi."),
 "4": ("Agony-Bible-4.png", "S. (= STAR?)", "A. STONE ALONE", "Gsl. = Gal.; “Thess.” has no number; four chapter numerals cannot be right as printed (see the emendation table)."),
 "5": ("Agony-Bible-5.png", "S.", "—", "“1st Cor., 27-29” has no chapter; ad 4 has “I. Cor., xv., 27-29”. “Oxo” as in ad 4 (“ox.o.”)."),
}

def ad_block(k):
    a = D["ads"][k]; img, to, frm, note = AD_META[k]
    return f'''<div class="adblk" id="ad{k}">
<h3>Ad {k} — {E(a["date"])}</h3>
<div class="twocol"><figure><a href="img/{img}"><img src="img/{img}" alt="Ad {k} as typed out by Klaus Schmeh"></a>
<figcaption>Ad {k} as shown in Schmeh’s post (his retyping of Gaffney’s transcription, not a scan of the newspaper). Click for the full size.</figcaption></figure>
<div><div class="kv"><div>Addressed to</div><div>{E(to)}</div><div>Signed</div><div>{E(frm)}</div><div>Paper</div><div>The Morning Post, London (personal column)</div></div>
<p class="small"><b>My transcription</b> (from the image):</p><pre>{E(a["text"])}</pre>
<p class="small muted">{E(note)}</p>
<button data-ad="{k}" data-v="printed">Open in the decoder (as printed)</button>
<button data-ad="{k}" data-v="emended">Open in the decoder (emended)</button></div></div></div>'''

def q(ref, text):
    return f'<span class="qv"><span class="qr">{E(ref)}</span> “{E(text)}”</span>'
K = lambda bk, c, v: re.sub(r"¶\s*", "", verse(B, bk, c, v))

# ---------------- extraction table ----------------
def ex_rows():
    rows = []
    for name, r in EX["rules"].items():
        sample = r["texts"].get("3") or ""
        sample = sample[:70] + ("…" if len(sample) > 70 else "")
        rows.append(f'<tr><td>{E(name)}</td><td class="n">{r["n"]} {r["unit"]}</td><td class="n">{r["score"]:.1f}</td><td class="n">{r["z"]:+.1f}</td><td class="mono small">{E(sample)}</td></tr>')
    return "\n".join(rows)

hr_html = "\n".join(
    f'<tr{" class=hl" if kind.startswith("control") and False else ""}><td>{ {"ad4":"Ad 4","ad3_4":"Ads 3 + 4","all5":"All five ads"}[b]}</td><td>{kind}</td><td class="n">{L}</td><td class="n">{S}</td><td class="n">{sc:,.0f}</td><td class="n">{"—" if acc < 0 else f"{acc*100:.1f}%"}</td></tr>'
    for b, kind, L, S, sc, acc in HR)

obs, nm = SR["observed"], SR["null_mean"]
CSS = open(os.path.join(HERE, "report.css")).read()
JS = open(os.path.join(HERE, "report.js")).read()

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Five Bible-reference ads in the Morning Post (1887–88): real Bible references, not a number cipher</title>
<style>
{CSS}
</style>
</head>
<body>
<header>
<h1>Five “Bible code” ads in the <i>Morning Post</i>, 1887–88</h1>
<div class="sub">Klaus Schmeh, Klausis Krypto Kolumne:
<a href="https://scienceblogs.de/klausis-krypto-kolumne/2016/07/12/fuenf-raetselhafte-zeitungsanzeigen-die-vor-allem-aus-bibelverweisen-bestehen/">“Fünf rätselhafte Zeitungsanzeigen, die vor allem aus Bibelverweisen bestehen”</a> (12 July 2016) and
<a href="https://scienceblogs.de/klausis-krypto-kolumne/2018/10/17/revisited-a-19th-century-bible-code/">“Revisited: A 19th century Bible code”</a> (17 Oct 2018). The ads come from Tony Gaffney’s (“Jean Palmer”) book <i>The Agony Column Codes &amp; Ciphers</i>.</div>
<div class="status">Explained, not a cipher: the references are real Bible references, and the message is the text of the verses. Thomas Ernst’s idea (numbers in disguise) fails every test. Some private words in the ads are still unexplained.</div>
<nav class="toc"><a href="#result">Result</a><a href="#ads">The five ads</a><a href="#readings">Reading each ad</a><a href="#notcipher">Why it is not a cipher</a>
<a href="#emend">Misprints</a><a href="#table">All references with KJV text</a><a href="#decoder">Decoder</a><a href="#encoder">Encoder</a><a href="#open">Open questions</a><a href="#found">How it was found</a><a href="#credits">Credits &amp; sources</a></nav>
</header>
<main>

<section id="result">
<h2>Result</h2>
<div class="hero">
<p>Five personal ads appeared in the London <i>Morning Post</i> between April 1887 and April 1888, all on Saturdays. Most of each ad is a list of Bible references. Schmeh asked whether the references hide a message (a book code or jargon code). In 2016 Thomas Ernst proposed that they are “number ciphers” dressed up as references. Schmeh found that convincing in 2018, and the ads have been listed as unsolved since.</p>
<p><b>They are not a cipher.</b> The numbers behave exactly like real verse references chosen for their meaning, and not at all like cipher numbers:</p>
<ul>
<li>All <b>67 of 67</b> printed verse ranges (“33-48”) run upwards. If the numbers were cipher symbols, about half would run downwards; the chance that none does is 1 in 10<sup>20</sup>.</li>
<li><b>{obs["v_ok"]} of {obs["v_n"]}</b> verse numbers exist in the cited chapter, and {obs["ch_ok"]} of {obs["ch_n"]} chapter numbers exist in the cited book. If the same numbers are shuffled among the same slots, the averages are {nm["v_ok"]:.0f} and {nm["ch_ok"]:.0f}.</li>
<li><b>{obs["end_hits"]}</b> ranges stop exactly at the last verse of a chapter or the last chapter of a book (e.g. Job 34:15-37, Isaiah 30 “to lxvi”, Hebrews “i. to xiii.”). Shuffled numbers give {nm["end_hits"]:.1f} on average.</li>
<li><b>{SP["starts"]} of {SP["n"]}</b> ranges begin at a paragraph mark (¶) of the King James Bible, and {SP["ends"]} end just before one. About {SP["exp_starts"]:.0f} of each would be expected by chance. The writer chose whole passages, such as the Lord’s Supper, the octaves of Psalm 119 and Daniel’s statue.</li>
<li>A homophonic solver that cracks same-sized English controls at 97–100% finds nothing in Ernst’s number streams. Eleven book-cipher extraction rules (first letters, n-th word, verse number as letter index, …) give no language either.</li>
</ul>
<p>Read in the King James Version, the verses form ordinary messages:</p>
<table class="t">
<tr><th>Ad</th><th>Date</th><th>Heading / signature</th><th>What the verses say</th></tr>
<tr><td>1</td><td>Sat., April 1887 (Easter time)</td><td>GROWING / —</td><td>A <b>lament and reproach</b>: a thorn in the flesh, “Is it nothing to you, all ye that pass by?”, “Reproach hath broken my heart … I looked for some to take pity, but there was none”, “thou art my trust from my youth”, “I ask therefore for what intent ye have sent for me?”. The words about 1854–55, “The Aze full” and “The Hitchors” are memories shared by the two people.</td></tr>
<tr><td>2</td><td>Sat., 11 June 1887</td><td>—</td><td><b>Plain text</b>: “I trust you to do all that is good and honourable.” God is a hiding place and guide (Ps 32:7-8) and does not change (Mal 3:6); “Let the Lord do what seemeth Him good” (1 Sam 3:18). Nothing is hidden. Rolf said so in 2016.</td></tr>
<tr><td>3</td><td>Sat., 24 Dec. 1887 (Christmas Eve)</td><td>STAR / “1. The Book”</td><td>A <b>Christmas sermon of messianic proof-texts</b>, the kind used in Victorian missions to Jews. It runs through Isaiah’s child prophecies, “the sceptre shall not depart from Judah … until Shiloh come” joined to “We have no king but Cæsar”, the Passion, Melchizedek, the messianic psalms, and Balaam’s “there shall come a Star out of Jacob” (Num 24). It ends with three personal proverbs (“Strive not with a man without cause …”).</td></tr>
<tr><td>4</td><td>Sat., 7 Apr. 1888 (after Easter)</td><td>S. – 10 SNTNCES / A. STONE ALONE</td><td>A <b>long sermon to “S.”</b> from the same writer (the same Genesis 49:10 + John 19 argument). It covers the law, repentance, the cost of following Christ and the coming kingdom, and ends with Daniel 2 (“the stone cut out … without hands”), Daniel 7 and 8 and Revelation 17–22. Running through it are pointed personal verses: Gen 3:12 (“The woman whom thou gavest to be with me”), Exod 20:14 (adultery), Gal 4:30 (“Cast out the bondwoman”), Song 8:8 (“We have a little sister”), Ps 120:7 (“I am for peace: but when I speak, they are for war”).</td></tr>
<tr><td>5</td><td>Sat., 14 Apr. 1888</td><td>S. / —</td><td>A <b>short follow-up to ad 4</b>. It repeats three of its items: 1 Cor 15:27-29, Song 8:8-9 + “Oxo”, and Job 34:15-37, which ad 4 had printed as the impossible “Job xxxvi., 15-37”. It adds Job 42 (Job repents and is restored).</td></tr>
</table>
<p class="small muted">Still open, because only the originals or the people involved could settle them: the private words (“The Aze full”, “The Hitchors”, “Oxo” / “ox.o.”, “10 SNTNCES”, “1. The Book”, “A. STONE ALONE”), who the people were, and the original newspaper scans. The scans are in the British Newspaper Archive, which blocked automated access.</p>
</div>
</section>

<section id="ads">
<h2>The five ads</h2>
<p>Schmeh did not show scans of the newspaper. His images are his own retyping of the text as transcribed by Tony Gaffney in <i>The Agony Column Codes &amp; Ciphers</i> (Schmeh, comment #12: “Abschriften aus Gaffney’s Buch, der ja selbst aus den Zeitungen abgeschrieben hat”, i.e. copies from Gaffney’s book, which was itself copied from the newspapers). So two rounds of copying lie between us and the 1887 print, and some of the misprints below may have come in during that copying. The dates are as Schmeh gives them; all five fall on Saturdays. Easter Sunday was 10 April 1887 and 1 April 1888.</p>
{"".join(ad_block(k) for k in "12345")}
</section>

<section id="readings">
<h2>Reading each ad</h2>
<p>The writer used the Authorised (King James) Version. The ranges match its chapter and verse numbers; Psalm 119:33-48 and 89-96 are exactly its 8-verse stanzas, which would not hold in the Vulgate/Douay numbering. Quotations below are from the KJV.</p>

<h3>Ad 1 — “GROWING” (April 1887)</h3>
<p>The free text is a string of shared memories: <i>1854–5 · Easter Week arrived, saw “The Aze full” · Staggered hence · My request your duty, years ago · Winter evenings · “The Hitchors”</i>. The references then give the writer’s feelings, in order:</p>
<div class="quotes">
{q("2 Cor 12:7-9", "there was given to me a thorn in the flesh … My grace is sufficient for thee")}
{q("Lam 1:12", K("Lam",1,12))}
{q("Lam 3:1, 17-28", "I am the man that hath seen affliction … thou hast removed my soul far off from peace … It is good that a man should both hope and quietly wait for the salvation of the Lord … He sitteth alone and keepeth silence")}
{q("Ps 69:19-20", K("Psa",69,20))}
{q("Ps 71:5", K("Psa",71,5))}
{q("Rom 9:13-31", "Jacob have I loved, but Esau have I hated … Hath not the potter power over the clay …")}
{q("Acts 10:29", K("Act",10,29))}
{q("Rev 2", "… thou hast left thy first love (2:4) … be thou faithful unto death (2:10)")}
{q("Ezek 19:12-14", "But she was plucked up in fury … This is a lamentation, and shall be for a lamentation.")}
{q("Ezek 42; 47; Heb 2:9", "the chambers of the temple; the river that heals; Jesus … should taste death for every man")}
</div>
<p><b>Reading:</b> someone who has carried a long sorrow since 1854–55, has found no comforter, has trusted God “from my youth”, and asks the other person why they “sent for” the writer. There is no hidden layer to decode. The quoted names are private allusions. Commenters guessed that “Hitchors” = “Hitchers” (Moritz) and that “Aze” = “Ace” (Epikouros), but nothing confirms either.</p>

<h3>Ad 2 — unsigned (11 June 1887)</h3>
<p>“I trust you to do all that is good and honourable. For the rest.” Then:</p>
<div class="quotes">{q("Ps 32:7-8", K("Psa",32,7) + " " + K("Psa",32,8))}
{q("Mal 3:6", K("Mal",3,6))}
{q("1 Sam 3:18 (quoted)", "It is the Lord: let him do what seemeth him good.")}</div>
<p><b>Reading:</b> “I leave it to you and to God, who does not change; He makes no mistakes.” This is exactly what Rolf wrote in comment #24 (2016). It is a plain message with nothing hidden.</p>

<h3>Ad 3 — “STAR” (Christmas Eve 1887)</h3>
<p>The order follows the classic Christian “evidences” addressed to Jewish readers:</p>
<ol class="tl">
<li><b>Prophecies of the Messiah:</b> Isa 2:1-5; 4; 7:14-16 (“Behold, a virgin shall conceive”); 9:1-7 (“For unto us a child is born”); 16:5; 11 (“a rod out of the stem of Jesse”); 22; 25:6-12 (“He will swallow up death in victory”); 27; 28; 30–66; Jer 23:5-8 (“THE LORD OUR RIGHTEOUSNESS”); Hos 4:17; Matt 26:26-28 (the Last Supper).</li>
<li><b>The “sceptre” argument:</b> {q("Gen 49:10", K("Gen",49,10))}, then {q("John 18:31", "It is not lawful for us to put any man to death")} and {q("John 19:15", "We have no king but Cæsar")}. In other words, the sceptre had left Judah, so Shiloh had come.</li>
<li><b>The rejection and its consequences:</b> Matt 27:24-25 (“His blood be on us, and on our children”), Matt 23:37-39, Luke 19:41-44, Luke 23:27-31 and Mark 14:53-64 (“Art thou the Christ? … I am”).</li>
<li><b>Christ as priest:</b> Heb 4:15; Isa 53; Gen 14:18 (Melchizedek); Ps 110; Hebrews 5 and all of Hebrews 1–13.</li>
<li><b>Further reading:</b> the messianic psalms (2, 22, 69, 16, 24, 14, 68, 89), Canticles, Acts 1–4, Romans 1–11 (with Israel’s future in chs. 9–11), Revelation, Exod 19 + 1 Cor 10 (“that Rock was Christ”), <b>Num 24</b> (“{E(K("Num",24,17))}”), Deut 18–32 (“a Prophet … like unto me”), 2 Sam 7 (the covenant with David), and Job 12, 19 (“I know that my redeemer liveth”) and 23.</li>
<li><b>Personal close:</b> {q("Prov 3:30", K("Pro",3,30))} {q("Prov 14:10", K("Pro",14,10))} {q("Prov 20:24", K("Pro",20,24))}</li>
</ol>
<p><b>Reading:</b> “Jesus is the promised Messiah; read the prophecies and the New Testament. Do not quarrel with me; only my heart knows my bitterness; my path is in God’s hands.” The heading STAR suits a Christmas Eve ad (the star of Num 24:17 and of Bethlehem). It may also be the addressee’s nickname; the name <i>Esther</i> is traditionally explained as “star”, but that is only a guess.</p>

<h3>Ad 4 — “S. – 10 SNTNCES … A. STONE ALONE” (7 April 1888)</h3>
<p>This is the same writer as ad 3. The ad repeats its idiosyncratic Gen 49:10 → John 19 argument (here John 19:21-22, “What I have written I have written”) and uses the same citation style. Its main themes, in order:</p>
<ul>
<li><b>God’s law:</b> Ps 119:33-48 and 89-96 (whole stanzas), Exod 19 and 20:1-19 (the Ten Commandments).</li>
<li><b>Repentance and waiting:</b> Hos 6:4; Isa 1:18 (“though your sins be as scarlet”); Ezek 24:25-27; 2 Pet 3:8-9 (“not willing that any should perish”); Rev 2:25 (“hold fast till I come”).</li>
<li><b>The cost of discipleship:</b> Matt 6:10; 10:29-42 (“a man’s foes shall be they of his own household”); 11:16-19; 17:24-27; 7:6-10; 9:14-17; Luke 10:38-41 (Martha and Mary); 12:25-48 (“Be ye therefore ready also”); Luke 7:5.</li>
<li><b>Wisdom and reproof:</b> Prov 25; 15:32-33; 25:11-13, 19 (“Confidence in an unfaithful man in time of trouble is like a broken tooth”); Prov 31 (the virtuous woman); Isa 28 (precept upon precept; 28:16 the tried corner <i>stone</i>; 28:20 “the bed is shorter than that a man can stretch himself on it”).</li>
<li><b>Resurrection and the kingdom:</b> Mark 4:26-33; 1 Cor 15:33-58 and 27-29; Luke 9:46-53; Matt 18:1-14.</li>
<li><b>Personal and accusing verses:</b> Song 8:8-9 (“{E(K("Sng",8,8))}”) followed by “ox.o.”; Ps 120:5-7 (“I am for peace: but when I speak, they are for war”); Gen 3:12 (“The woman whom thou gavest to be with me, she gave me of the tree”); Exod 20:5, 14 (“Thou shalt not commit adultery”); Isa 57:3 (“the seed of the adulterer and the whore”); Gal 4:30 (“Cast out the bondwoman and her son”); Rom 12:18 (“If it be possible … live peaceably with all men”); Luke 19:8 (Zacchæus: “if I have taken any thing from any man by false accusation, I restore him fourfold”).</li>
<li><b>Consolation of Zion:</b> Isa 57:15-21; 58:3-14; 29:15-24; 17:7-8; 66; 65:18-25; 49; 12; 60; 48:9-11 (“the furnace of affliction”); 51:21-23 (the cup of trembling taken away); 40:6-8, 28-31 (“they that wait upon the Lord shall renew their strength”).</li>
<li><b>Prophecy, read in the usual Protestant way:</b> Dan 2 (the statue and “the stone … cut out of the mountain without hands”, cited three times: 2:31-45, 39-45, 41-45); Dan 5:28; 7; 8; Rev 12; 13:18; 17 (“MYSTERY, BABYLON THE GREAT”); 19; 2 Thess 2:8; Gen 10:10 (Babel); Dan 12:4, 13; Rev 1, 5 and 22 (“I am … the bright and morning star”, 22:16).</li>
</ul>
<p><b>Reading:</b> a long sermon to “S.” (probably the STAR of ad 3): keep God’s law, repent, wait, be ready for Christ’s return. Running through it is a private quarrel that seems to involve a woman, a “little sister”, a charge of unfaithfulness and the wish for peace. The signature A. STONE ALONE echoes the stone of Daniel 2, which the ad cites three times. “SNTNCES” is “sentences” (Bernhard Gruber, Sascha). In Victorian church language a “sentence” is a short passage of Scripture, like the opening Sentences of Morning Prayer in the Book of Common Prayer. What the “10” counts is unknown. It might number the ad in a series, as “1. The Book” might at the end of ad 3, but without the other ads this cannot be checked.</p>

<h3>Ad 5 — “S.” (14 April 1888)</h3>
<div class="quotes">{q("1 Cor 15:27-29", K("1Co",15,27)[:95] + " …")}
{q("Song 8:8-9", K("Sng",8,8))}
<span class="qv"><span class="qr">Oxo</span> (also “ox.o.” in ad 4, right after the same Song 8:8-9)</span>
{q("Job 34:15-37", "If now thou hast understanding, hear this … Surely it is meet to be said unto God, I have borne chastisement, I will not offend any more …")}
{q("Job 42", "I abhor myself, and repent in dust and ashes … the Lord gave Job twice as much as he had before")}</div>
<p><b>Reading:</b> a one-week follow-up that picks three items out of ad 4. One of them is the Job reference that ad 4 had printed as an impossible chapter (Job 36 has only 33 verses), so ad 5 is probably a correction as well as a reminder. Job 42 adds the hoped-for end: repentance and restoration.</p>
</section>

<section id="notcipher">
<h2>Why it is not a cipher</h2>
<p>Thomas Ernst (comments #18–#23, 2016) read the ads as number ciphers. In his reading, roman and arabic numerals are the same, the book names are decoys, and the number streams are probably homophonic, with numbers above 26 as extra homophones or a small nomenclator. Schmeh adopted this in 2018. If it were true, the numbers would have been chosen for the letters they stand for. Bible structure would then play no part, and the streams would solve as language. Every test below says the opposite.</p>

<h3>1. Ranges always run upwards</h3>
<p>The five ads print 67 ranges of the form <span class="mono">a-b</span>. In all 67, <span class="mono">a &lt; b</span>. Under a cipher, the two numbers of a “range” are two consecutive cipher symbols, and they would be in either order about equally often. P(67 of 67) ≈ 0.5<sup>67</sup> ≈ 7×10<sup>−21</sup>.</p>

<h3>2. The numbers fit the Bible</h3>
<p>Script <code>work/stats_refs.py</code> takes every reference as printed, without emendations, and checks it against the KJV. The null model keeps every book name and the layout of each citation, and shuffles each ad’s numbers among its own slots (20,000 shuffles).</p>
<table class="t"><tr><th>Statistic</th><th>Observed</th><th>Shuffled (mean)</th><th>P(shuffled ≥ observed)</th></tr>
<tr><td>chapter numbers that exist in the book</td><td class="n">{obs["ch_ok"]} / {obs["ch_n"]}</td><td class="n">{nm["ch_ok"]:.1f}</td><td class="n">&lt; 1/{SR["N"]}</td></tr>
<tr><td>verse numbers that exist in the chapter</td><td class="n">{obs["v_ok"]} / {obs["v_n"]}</td><td class="n">{nm["v_ok"]:.1f}</td><td class="n">&lt; 1/{SR["N"]}</td></tr>
<tr><td>ranges ending on the last verse of a chapter (or last chapter of a book)</td><td class="n">{obs["end_hits"]}</td><td class="n">{nm["end_hits"]:.1f}</td><td class="n">&lt; 1/{SR["N"]} (Poisson ≈ 10<sup>−18</sup>)</td></tr>
</table>
<p class="small">Examples of exact chapter ends: Matt 10:29-<b>42</b>, Matt 17:24-<b>27</b>, Matt 23:37-<b>39</b>, 1 Cor 15:33-<b>58</b>, Isa 25:6-<b>12</b>, Isa 28:1-<b>29</b>, Isa 29:15-<b>24</b>, Isa 57:15-<b>21</b>, Isa 58:3-<b>14</b>, Isa 65:18-<b>25</b>, Ezek 24:25-<b>27</b>, Dan 7:17-<b>28</b>, Ps 120:5-<b>7</b>, Rev 5:11-<b>14</b>, Rev 17:16-<b>18</b>, Job 34:15-<b>37</b>, Isaiah “xxx. to <b>lxvi</b>”, Hebrews “i. to <b>xiii</b>”, Galatians “iii. to <b>vi</b>”.</p>

<h3>3. The ranges are whole passages</h3>
<p>The King James Bible marks its paragraphs with ¶ (through Acts 20). In the {SP["n"]} ranges that fall in chapters with such marks, <b>{SP["starts"]}</b> start at a ¶ or verse 1, and <b>{SP["ends"]}</b> end just before a ¶ or at the end of the chapter. About {SP["exp_starts"]:.1f} of each would be expected by chance (binomial p ≈ 10<sup>−15</sup>). Without the three emended references the figures are 31 and 29 of 47. Examples: Isa 9:1-7, Jer 23:5-8, Matt 26:26-28, Luke 19:41-44, Luke 23:27-31, Matt 11:16-19, Matt 9:14-17, Luke 22:31-38, Dan 2:31-45. Ps 119:33-48 and 89-96 (Psalms has no ¶ in this edition) are exactly the stanzas He + Vau and Lamed. Script: <code>work/stats_pilcrow.py</code>.</p>

<h3>4. Homophonic solve of Ernst’s number streams</h3>
<p>I extracted the number streams from my transcription with <code>work/numstream.py</code>. Ad 1’s stream is identical to Ernst’s. I ran them through <code>work/azsolve.c</code>, a C port of Jarl Van Eycke’s AZdecrypt homophonic solver, with the jarlve 5-gram table, 16 restarts × 3 million iterations. Each stream was run forwards and reversed. Each also had three controls of the same length and the same number of distinct symbols: English prose from Project Gutenberg #1661, enciphered homophonically.</p>
<table class="t"><tr><th>Stream</th><th>Run</th><th>Length</th><th>Distinct numbers</th><th>Best score</th><th>Control accuracy</th></tr>
{hr_html}
</table>
<p class="small">The controls solve almost perfectly at the same size. The real streams score some 2,000–3,500 points lower and do no better forwards than backwards, which is what non-language does. The best real “solution” is the usual overfitted gibberish. All outputs are in <code>results/homophonic/</code>.</p>

<h3>5. Book-cipher extraction rules</h3>
<p>Script <code>work/extract.py</code> applies these rules to all cited verses (each whole-chapter reference counts as its first verse). It scores each output with the English 4-gram table and compares the score with shuffles of the same output: letters are shuffled for letter rules, word order for word rules. As calibration, real English gives z = {EX["calibration"]["letters709"][1]:+.0f} for 709 letters, {EX["calibration"]["letters234"][1]:+.0f} for 234 letters, and {EX["calibration"]["words709"][1]:+.0f} for 709 words.</p>
<table class="t"><tr><th>Rule</th><th>Size</th><th>4-gram score / letter</th><th>z vs shuffles</th><th>Start of the output for ad 3</th></tr>
{ex_rows()}
</table>
<p class="small">None comes near the calibration values. The decoder below lets you try every rule on any ad and in either translation.</p>
</section>

<section id="emend">
<h2>Misprints (emendations)</h2>
<p>Nine printed references cannot be right as they stand. In each case the fix is a single misread letter (l/i, x/l, s/a) or a missing number. The real-reference reading predicts this kind of error, and the fixes all point to chapters that suit the context. In two cases the corrected range starts at a ¶ and ends on the chapter’s last verse.</p>
<table class="t"><tr><th>Ad</th><th>Printed</th><th>Problem</th><th>Read as</th><th>Support</th></tr>
<tr><td>1</td><td class="mono">chap. xivii.</td><td>not a Roman numeral (Ernst read 16)</td><td>Ezek 47 (xlvii)</td><td>Epikouros; the ad’s Ezekiel chapters run upwards (19, 42, 4?). Ezek 47 (the healing river) follows Ezek 42 (the temple chambers).</td></tr>
<tr><td>3</td><td class="mono">Gen. lix., 10</td><td>Genesis has 50 chapters</td><td>Gen 49:10</td><td>Ad 4 prints “Gen. xlix., 10” followed by John 19, the same argument.</td></tr>
<tr><td>4</td><td class="mono">ix., 22</td><td>Isaiah 9 has 21 verses</td><td>Isa 60:22 (lx)</td><td>Last verse of Isa 60; ad 4 cites Isa 60:8, 13, 18 later.</td></tr>
<tr><td>4</td><td class="mono">Gsl. iv., 30</td><td>no book “Gsl.”</td><td>Gal 4:30</td><td>Epikouros. “Cast out the bondwoman and her son”.</td></tr>
<tr><td>4</td><td class="mono">Thess., ii., 8</td><td>no 1 or 2</td><td>2 Thess 2:8 (or 1 Thess 2:8)</td><td>2 Thess 2:8 (“that Wicked … whom the Lord shall consume”) fits the surrounding Daniel/Revelation run. 1 Thess 2:8 (“being affectionately desirous of you”) would be a personal note.</td></tr>
<tr><td>4</td><td class="mono">Job xxxvi., 15-37</td><td>Job 36 has 33 verses</td><td>Job 34:15-37</td><td>Ad 5 prints “Job. xxxiv., 15-37”. Job 34 has exactly 37 verses.</td></tr>
<tr><td>4</td><td class="mono">ii., 21-23</td><td>Isaiah 2 has 22 verses</td><td>Isa 51:21-23 (li)</td><td>51:21 begins with ¶ and 51:23 is the last verse: “thou afflicted … I have taken out of thine hand the cup of trembling”.</td></tr>
<tr><td>4</td><td class="mono">xi., 6-8, 28-31</td><td>Isaiah 11 has 16 verses</td><td>Isa 40:6-8, 28-31 (xl)</td><td>40:28 begins with ¶ and 40:31 is the last verse. These are the two best-known passages of Isa 40 (“All flesh is grass”; “they that wait upon the Lord”).</td></tr>
<tr><td>5</td><td class="mono">1st Cor., 27-29</td><td>no chapter</td><td>1 Cor 15:27-29</td><td>Ad 4 prints “I. Cor., xv., 27-29”.</td></tr>
</table>
<p class="small">Other small points: ad 1 “lI.” = II.; “1xvi”, “1xv” = lxvi, lxv; ad 2 “goog” = good; Ps 14 in ad 3 might be a misprint for Ps 45 (xlv), the royal psalm quoted in Heb 1:8. I have not changed that one.</p>
</section>

<section id="table">
<h2>All references with the KJV text</h2>
<p class="small">Emended reading, King James Version (Pure Cambridge Edition text). <span class="pil">¶</span> = paragraph mark in the KJV. For whole chapters only verse 1 is shown; the decoder shows any chapter in full.</p>
{"".join(f'<h3 id="t{k}">Ad {k}</h3><div class="tabwrap"><table class="t reft"><tr><th>Printed</th><th>Reference</th><th>Text (KJV)</th></tr>{ref_rows(int(k))}</table></div>' for k in "12345")}
</section>

<section id="decoder">
<h2>Decoder / visualizer</h2>
<div class="tool">
<p class="small">Paste any Victorian-style reference list (e.g. <span class="mono">Psa. xxxii., 7, 8; Mal. iii., 6.</span> or <span class="mono">Ps 32:7-8</span>). The parser understands roman chapters, arabic verses, “chap.”/“v.”, ranges with “-” and “to”, and numbered books (“II. Cor.”, “1st Cor.”). Impossible references are flagged in red. Load an ad:
{" ".join(f'<button data-ad="{k}" data-v="printed">Ad {k} printed</button><button data-ad="{k}" data-v="emended">Ad {k} emended</button>' for k in "12345")}</p>
<textarea id="dIn" rows="5"></textarea>
<div class="row"><label>Translation <select id="dTr"><option value="KJV">KJV (1611/1769)</option><option value="ASV">ASV 1901 (Revised Version family)</option></select></label>
<label>Read as <select id="dRule"></select></label>
<label>Whole chapters <select id="dWhole"><option value="first">first verse only</option><option value="all">all verses</option></select></label>
<button id="dGo">Decode</button></div>
<div class="small muted">Extracted message / text:</div>
<div class="out" id="dMsg"></div>
<div id="dOut" class="refs"></div>
</div>
</section>

<section id="encoder">
<h2>Encoder</h2>
<div class="twocol">
<div class="tool">
<h3>A. Write a message the 1887 way</h3>
<p class="small">The ads use this method: pick verses whose wording says what you mean, then print only their addresses. Type one idea per line. Each line is searched in the KJV (verses containing all its words, exact phrase first). Click a verse to add it, and the ad text is assembled in the period style.</p>
<textarea id="eIn" rows="4">I change not
hiding place
seemeth him good</textarea>
<div class="row"><button id="eGo">Find verses</button><button id="eClear">Clear picks</button><button id="eTry">Read it in the decoder</button></div>
<div id="eCand"></div>
<div class="small muted">Your ad:</div><div class="out" id="eOut"></div>
<div id="ePicked" class="refs"></div>
</div>
<div class="tool">
<h3>B. For comparison: a real hidden-letter cipher</h3>
<p class="small">This is what the ads would look like if they hid letters, for example as the first letter of each verse. Every letter gets a random verse that starts with it. The result is scattered single verses, with no ranges and no whole passages, which is unlike every one of the five ads. “Read it in the decoder” checks it with the first-letter rule.</p>
<input type="text" id="aIn" value="meet me at the bridge" style="width:100%">
<div class="row"><button id="aGo">Encode</button><button id="aTry">Read it in the decoder</button></div>
<div class="out" id="aOut"></div>
</div>
</div>
</section>

<section id="open">
<h2>Open questions</h2>
<ul>
<li><b>The original scans.</b> The Morning Post is digitized in the <a href="https://www.britishnewspaperarchive.co.uk/">British Newspaper Archive</a> (and in Gale’s 19th Century British Newspapers). Both are paywalled, and BNA’s search returned a Cloudflare check to curl and to headless Chrome. With the scans, the exact day of ad 1 and the suspect numerals (xivii, lix, ix 22, xxxvi, ii, xi, ox.o./Oxo) could be checked. One could also look for the other ads of the series that “1. The Book” and “10 SNTNCES” seem to imply, and for replies from STAR / S. / GROWING.</li>
<li><b>“Oxo” / “ox.o.”</b> It stands after Song 8:8-9 in both ads, with no chapter. Suggestions so far: Oxford (Thomas, Jerry McCarthy: “Oxon”, an Oxford-printed KJV), or a family sign such as kisses. A further possibility is that it was misread from “x.”, i.e. Song 8:10 “I am a wall, and my breasts like towers”, which completes the little-sister passage. None of these can be checked without the print. (The OXO beef-stock brand only dates from 1899.)</li>
<li><b>“The Aze full”, “The Hitchors”, “1854-5”, “Staggered hence”, “My request your duty”</b>: private references. Ad 1 may be by a different writer, since it cites “chap. … v. …” where the others use “Book roman., arabic” (Epikouros noted this). It shares with ad 4 only Peter’s vision (Acts 10:11 / 11:1-10) and Revelation 2.</li>
<li><b>Who were they?</b> STAR / S. (ads 3–5) and A. STONE ALONE look like one correspondence. The theology (proof-texts for Jews, Daniel’s four kingdoms, Babylon of Revelation 17) is that of an evangelical Protestant of the 1880s.</li>
</ul>
</section>

<section id="found">
<h2>How it was found</h2>
<ol class="tl">
<li>I downloaded Schmeh’s 2016 post with all 25 comments and the 2018 follow-up with 3 comments, plus the five images, and transcribed the images myself (<code>work/refs.py</code> → <code>data/refs.json</code>).</li>
<li>I looked up every reference in the KJV. The verses read as connected texts, such as the Gen 49:10 → John 18:31 → John 19:15 chain in ad 3, which is a standard 19th-century argument. That suggested genuine references.</li>
<li>To test Ernst’s cipher idea against that, I measured what a cipher would destroy: range direction, verse existence, chapter-end coincidences and paragraph alignment (<code>work/stats_refs.py</code>, <code>work/stats_pilcrow.py</code>).</li>
<li>I solved the number streams as homophonic ciphers with controls (<code>work/make_homo_inputs.py</code>, <code>work/run_homo.sh</code>, <code>work/azsolve.c</code>) and tried 11 extraction rules (<code>work/extract.py</code>). All came out negative, while the calibrations were strongly positive.</li>
<li>The emendations came out of the validity check: every impossible reference has a one-letter fix that lands on a fitting passage. That is how real references with typesetting errors behave.</li>
<li>I tried to find the originals in the British Newspaper Archive, Newspapers.com, Findmypast, archive.org full text and Google Books. All were blocked or had nothing. This is documented above as the main remaining lead.</li>
</ol>
</section>

<section id="credits">
<h2>Credits &amp; sources</h2>
<ul>
<li><b>Klaus Schmeh</b>, Klausis Krypto Kolumne: <a href="https://scienceblogs.de/klausis-krypto-kolumne/2016/07/12/fuenf-raetselhafte-zeitungsanzeigen-die-vor-allem-aus-bibelverweisen-bestehen/">2016 post</a> (German, 25 comments; images <code>img/Agony-Bible-1..5.png</code>, banner <code>img/Agony-Bible-bar.png</code>) and <a href="https://scienceblogs.de/klausis-krypto-kolumne/2018/10/17/revisited-a-19th-century-bible-code/">2018 English follow-up</a> (3 comments).</li>
<li><b>Tony Gaffney</b> (pen name <b>Jean Palmer</b>), <i>The Agony Column Codes &amp; Ciphers</i> (2005), who found and transcribed the ads from <i>The Morning Post</i>.</li>
<li>Commenters on the 2016 post (names as shown there), with what each contributed. Comments were in German; my English summaries:
<ul class="small">
<li><a href="https://scienceblogs.de/klausis-krypto-kolumne/2016/07/12/fuenf-raetselhafte-zeitungsanzeigen-die-vor-allem-aus-bibelverweisen-bestehen/#comment-796403">Thomas #1</a>: “Cantt.” = Canticles = Song of Solomon. <a href="https://scienceblogs.de/klausis-krypto-kolumne/2016/07/12/fuenf-raetselhafte-zeitungsanzeigen-die-vor-allem-aus-bibelverweisen-bestehen/#comment-796592">#16</a>: “Oxo” perhaps <i>Oxoniensis</i> (the Oxford 1769 KJV); a book code would need an exact text; long verse runs make a book code unlikely. <a href="https://scienceblogs.de/klausis-krypto-kolumne/2016/07/12/fuenf-raetselhafte-zeitungsanzeigen-die-vor-allem-aus-bibelverweisen-bestehen/#comment-796866">#21</a>: suspected homophones in Ernst’s numbers.</li>
<li><b>Peter Lichtenberger</b> #2: “Oxo” has no chapter. <b>Moritz</b> #3, #5: “Hitchors” ≈ “Hitchers”; “Sprüche” would be Proverbs. <b>Crazee</b> #4, #6. <b>Bernhard Gruber</b> #7: SNTNCES = “sentences”. <b>Eberhard Bauer</b> #8 (Scots guess for “Aze”), <b>Dampier</b> #9 (a joke about poison), <b>Notula</b> #10 (“The Aze” as a pub), <b>Jolly Roger</b> #14.</li>
<li><a href="https://scienceblogs.de/klausis-krypto-kolumne/2016/07/12/fuenf-raetselhafte-zeitungsanzeigen-die-vor-allem-aus-bibelverweisen-bestehen/#comment-796456">Epikouros #11</a>: the misprints xivii → xlvii and Gsl. → Gal.; Hitchers / Ace; at least three citation styles (ad 1 alone, 2+3, 4+5).</li>
<li><b>kud gt</b> #13 (the repeated Dan 2 ranges; “10 sentences” as a count). <b>cimddwc</b> #17.</li>
<li><a href="https://scienceblogs.de/klausis-krypto-kolumne/2016/07/12/fuenf-raetselhafte-zeitungsanzeigen-die-vor-allem-aus-bibelverweisen-bestehen/#comment-796560">Piper #15</a>: all ads on Saturdays; 9 Apr 1887 = Holy Saturday, 24 Dec 1887 = Christmas Eve; suggested an n-th-word book code (tested above).</li>
<li><a href="https://scienceblogs.de/klausis-krypto-kolumne/2016/07/12/fuenf-raetselhafte-zeitungsanzeigen-die-vor-allem-aus-bibelverweisen-bestehen/#comment-796855">Thomas Ernst #18</a>, <a href="https://scienceblogs.de/klausis-krypto-kolumne/2016/07/12/fuenf-raetselhafte-zeitungsanzeigen-die-vor-allem-aus-bibelverweisen-bestehen/#comment-796858">#20</a>, #22, #23: the number-cipher hypothesis, number transcripts and frequency counts. Tested and rejected here, but his transcripts of ads 1 and 2 match mine.</li>
<li><a href="https://scienceblogs.de/klausis-krypto-kolumne/2016/07/12/fuenf-raetselhafte-zeitungsanzeigen-die-vor-allem-aus-bibelverweisen-bestehen/#comment-797362">Rolf #24</a>: ad 2 is a general Christian encouragement with no hidden message. This report reaches the same verdict for all five.</li>
<li><b>michanya</b> #25.</li>
</ul></li>
<li>Commenters on the 2018 post: <b>Jerry McCarthy</b> (Cantab/Oxon), <b>Thomas</b> (Canticles; Oxo = Oxford), <b>Sascha</b> (SNTNCES = sentences).</li>
<li>Bible texts: <a href="https://github.com/scrollmapper/bible_databases">scrollmapper/bible_databases</a> (KJV Pure Cambridge Edition with the 1611 paragraph marks; KJV; ASV), converted to <code>data/bible_kjv.js</code> and <code>data/bible_asv.js</code> by <code>work/make_bible_js.py</code>.</li>
<li>Language model: Jarl Van Eycke’s AZdecrypt n-gram tables (jarlve_reddit 4- and 5-grams). Control prose: Project Gutenberg #1661 (Conan Doyle, <i>The Adventures of Sherlock Holmes</i>).</li>
</ul>
<h3>Files</h3>
<p class="small"><code>src/</code> saved blog pages · <code>img/</code> Schmeh’s ad images · <code>work/refs.py</code> structured transcription → <code>data/refs.json</code> · <code>work/bible.py</code> lookup · <code>work/dump_ads.py</code> verse listing · <code>work/numstream.py</code> Ernst-style number streams · <code>work/stats_refs.py</code> → <code>data/stats_refs.json</code> · <code>work/stats_pilcrow.py</code> → <code>data/stats_pilcrow.json</code> · <code>work/extract.py</code> → <code>results/extraction.json</code> · <code>work/make_homo_inputs.py</code>, <code>work/run_homo.sh</code>, <code>work/azsolve.c</code> → <code>results/homophonic/</code> · <code>work/report.js</code>, <code>work/report.css</code>, <code>work/build_report.py</code> → <code>index.html</code>.</p>
</section>
</main>
<script>
const AD_TEXT = {json.dumps(AD_TEXT, ensure_ascii=False)};
{JS}
</script>
<script src="data/bible_kjv.js" defer></script>
</body>
</html>
'''
open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(page)
print("index.html", len(page))
