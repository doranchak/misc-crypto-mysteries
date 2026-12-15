"""build_report.py: build index.html (report + notice browser + encoder/decoder) from
data/transcriptions/*.tsv, results/classes.tsv, results/readings.tsv, data/table_library.json, data/notices.json."""
import sys, os, re, json, html
from collections import Counter, defaultdict
os.chdir(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, 'work')
from screen import load_trans

R = load_trans()
N = json.load(open('data/notices.json'))
U = [n for n in N if n['unsolved']]
lib = json.load(open('data/table_library.json'))
CL = {}
for l in open('results/classes.tsv'):
    if l[0] != '#':
        f = l.rstrip('\n').split('\t'); CL[int(f[0])] = f
RD = {}
for l in open('results/readings.tsv'):
    if l[0].isdigit():
        f = l.rstrip('\n').split('\t') + [''] * 5; RD[int(f[0])] = f
E = html.escape
BASE = 'https://www.apprendre-en-ligne.net/crypto/Figaro/'
nsolved = sum(1 for v in RD.values() if v[1] == 'solved'); npart = sum(1 for v in RD.values() if v[1] == 'partial')
cat = Counter(CL[i][4] for i in CL)
stats = dict(total=len(N), dec=sum(1 for n in N if not n['unsolved']), uns=len(U))

def imgp(i): return 'img/' + U[i]['img'].replace('/', '_')
def orig(i): return BASE + U[i]['img']
def mid(i):  # Müller-style id used as mail subject
    return U[i]['img'].split('/')[-1].rsplit('.', 1)[0]

# ---------------- groups of readings by system ----------------
GROUPS = [
    ('t29', 'DIA / DJA digit table, 1879-1883 (12 notices, new)', [120, 121, 157, 176, 177, 209, 213, 215, 218, 225, 237, 254],
     'Müller had solved the DIA and DJA notices of 1879-1883 with a table in which each digit is a letter and a digit followed by a comma is a second letter. The same table, applied with the comma rule, reads twelve more notices (unsigned, "N. D. J." or "2") that had been left aside because they look like bare digit strings with stray d, j and n (d = m, j = s, n = a). Several end with "ma DJA".'),
    ('vig', 'Vigenère CEAD of the C. H. / V. E. correspondent (10 notices, new)', [230, 258, 269, 271, 292, 578, 637, 644, 659, 665],
     'Müller identified the C. H. and V. E. notices (1883-1890) as a Vigenère with key CEAD on a 25-letter alphabet without W. The unread ones only encipher a few words at the end, and the writer often restarts the key at a new word or slips one place, so a fixed-period solver misses them. A Viterbi decoder that lets the key position jump at a cost recovers them all; the 1882 notice uses the rotation ECAD.'),
    ('cd', 'Vigenère CD, the "25." series of 1894 (5 notices)', [766, 767, 768, 769, 770],
     'Each letter is moved 2 or 3 places (key CD, shifts 2 and 3 alternating) on the 25-letter alphabet; Müller lists the same key for the "54" notices of October 1893. The writer loses step often, which is why the first pass found it as an irregular +1..+4 shift.'),
    ('c25', 'Caesar shifts on the 25-letter alphabet (13 notices)', [141, 619, 655, 263, 248, 870, 893, 900, 272, 851, 581, 582, 584],
     'Single shifts of the alphabet without W, usually applied only to the sensitive words. The Y7 notices of November 1889 use +11 and print the cipher letter m as 3 (as the Y7 writer did with the reversed alphabet in December).'),
    ('c26', 'Caesar shifts on 26 letters (3 notices)', [437, 726, 917], ''),
    ('rev', 'Reversed alphabets: Müller\'s table T18 (a↔z … m=m, no W) and plain Atbash (5 notices)', [173, 217, 219, 199, 751], ''),
    ('zz', 'The ZZ table of November 1881 (5 notices)', [204, 221, 222, 232, 197],
     'Müller\'s ZZ table of 1881-11-01 to 1881-12-01 (T47) also reads the "5" notices of 1882 and the Berami notice; two letters missing from his table are added: p = h (chérie, Berthe) and t = y (soyez).'),
    ('ariste', 'The ARISTE table T23 (2 notices)', [196, 58], 'In #196 every word is also written backwards: the heading LTTLNNDLI is "Jeannette".'),
    ('r', 'R alphabets of 1876 and 1879 with false word division (3 notices)', [53, 135, 172],
     'The cipher groups do not follow the word breaks (cmbhs igevg sombac … = souha itfet amours …), which defeats a word-by-word screen; joining the groups and scoring without spaces finds them.'),
    ('num', 'Number tables: 1875 table T4 and the YVES table T62 (4 notices)', [8, 12, 573, 579], ''),
    ('vow', 'Digits-for-vowels tables: bonjour, L363, LILI, 222, Po, "42" (12 notices)', [18, 20, 186, 599, 602, 574, 636, 638, 750, 621, 179, 181],
     'In the 222 notices the printed letter l and digit 1 are the same glyph: l = m and 1 = a; 0 and 9 are o and q.'),
    ('t35', 'Müller\'s system 18800803 (1 notice)', [154], ''),
    ('mono', 'Mono-alphabetic substitution solved from scratch (1 notice)', [183], 'The ANONYME notice of 1 July 1881: the key was recovered by simulated annealing and finished by hand from the patterns demande / mensonge / réponses.'),
    ('anbie', '"Anbie" (1 notice, partial)', [212], ''),
    ('back', 'Words written backwards (2 notices)', [63, 935], ''),
    ('plain', 'Not a cipher: abbreviated text (2 notices)', [640, 264], ''),
]
grouped = {i for g in GROUPS for i in g[2]}
missing = sorted(set(RD) - grouped)
if missing: print('readings not in a group:', missing)

# ---------------- key tables ----------------
A25 = 'abcdefghijklmnopqrstuvxyz'; A26 = 'abcdefghijklmnopqrstuvwxyz'
def keyrow(pairs, title, note=''):
    th = ''.join(f'<th>{E(c)}</th>' for c, p in pairs); td = ''.join(f'<td>{E(p)}</td>' for c, p in pairs)
    return (f'<h3>{title}</h3>' + (f'<p class="small muted">{note}</p>' if note else '') +
            f'<div class="kt"><table class="key"><tr><td class="lab">cipher</td>{th}</tr><tr><td class="lab">plain</td>{td}</tr></table></div>')
def libpairs(k, extra=None):
    ps = [(c, p if p else '—') for c, p in lib[k]['pairs']]
    if extra:
        d = dict(ps); d.update(extra); ps = sorted(d.items(), key=lambda x: (len(x[0]), x[0]))
    return ps
KEYS = []
KEYS.append(keyrow([('0', 'r'), ('1', 'e'), ('1,', 'v'), ('2', 't'), ('2,', 'l'), ('3', 'n'), ('3,', 'h'), ('4', 'c'), ('4,', 'y'), ('5', 'i'), ('5,', 'x'),
                    ('6', 'u'), ('6,', 'f'), ('7', 'd'), ('7,', 'p'), ('8', 'o'), ('8,', 'j'), ('9', 'b'), ('9,', 'q'), ('d', 'm'), ('e', 'g'), ('i', 'z'), ('j', 's'), ('n', 'a')],
                   'DIA / DJA table (Müller\'s table, library T29)', 'A digit followed by a comma is a different letter: 1 = e but 1, = v. Example (#218): 8,19062,17121 2,1 7,0861,1 0134 n4867,j 719n5j = je brûle de te le prouver enc[ore] à coups de bais[ers].'))
for key in ('cead', 'ecad', 'cd'):
    rows = ''
    for k in key:
        sh = A25.index(k)
        rows += f'<tr><td class="lab">key {k.upper()} (+{sh})</td>' + ''.join(f'<td>{A25[(i + sh) % 25]}</td>' for i in range(25)) + '</tr>'
    KEYS.append(f'<h3>Vigenère key {key.upper()}, 25-letter alphabet (no W)</h3><div class="kt"><table class="key"><tr><td class="lab">plain</td>' +
                ''.join(f'<th>{c}</th>' for c in A25) + f'</tr>{rows}</table></div>')
rows = ''
for k, who in ((1, '#272'), (2, '#870'), (4, '#248'), (5, '#893, #900'), (9, '#141, #619'), (11, 'Y7 #581, #582, #584'), (15, '#655'), (17, '#263'), (24, '#851 (= −1)')):
    rows += f'<tr><td class="lab">+{k} <span class="muted">{who}</span></td>' + ''.join(f'<td>{A25[(i + k) % 25]}</td>' for i in range(25)) + '</tr>'
KEYS.append('<h3>Caesar shifts used on the 25-letter alphabet</h3><p class="small muted">Row = cipher letter written for each plain letter. In #141 the writer also writes z for i.</p><div class="kt"><table class="key"><tr><td class="lab">plain</td>' + ''.join(f'<th>{c}</th>' for c in A25) + f'</tr>{rows}</table></div>')
rows = ''
for k, who in ((11, '#437'), (17, '#726'), (25, '#917 (= −1)')):
    rows += f'<tr><td class="lab">+{k} <span class="muted">{who}</span></td>' + ''.join(f'<td>{A26[(i + k) % 26]}</td>' for i in range(26)) + '</tr>'
KEYS.append('<h3>Caesar shifts used on 26 letters</h3><div class="kt"><table class="key"><tr><td class="lab">plain</td>' + ''.join(f'<th>{c}</th>' for c in A26) + f'</tr>{rows}</table></div>')
KEYS.append(keyrow(libpairs(18), 'Reversed 25-letter alphabet (Müller\'s T18; Y7 and many others, 1877-1897)', 'Used by #173, #199, #217, #219. #751 uses plain Atbash on 26 letters (a↔z, b↔y …).'))
KEYS.append(keyrow(libpairs(47, {'p': 'h', 't': 'y'}), 'ZZ table of November 1881 (T47) with p = h and t = y added here'))
KEYS.append(keyrow(libpairs(23), 'ARISTE table (T23, 1878)'))
KEYS.append(keyrow(libpairs(27), 'R alphabet of 1879 (T27)'))
KEYS.append(keyrow(libpairs(11), 'R / MINA alphabet of 1876 (T11)'))
KEYS.append(keyrow(libpairs(4), 'Number table of 1875 (T4)'))
KEYS.append(keyrow(libpairs(62), 'YVES number table (T62)'))
KEYS.append(keyrow(libpairs(9), 'bonjour table (T9)'))
KEYS.append(keyrow(libpairs(13), 'L363 table (T13)'))
KEYS.append(keyrow(libpairs(67), 'LILI table (T67); 0 = n added here'))
KEYS.append(keyrow(libpairs(74), '222 table (T74)'))
KEYS.append(keyrow(libpairs(73), 'Po table (T73)'))
KEYS.append(keyrow(libpairs(40), '"42" table of May 1881 (T40)'))
KEYS.append(keyrow(libpairs(42), '"unique" table of 1881-1887 (T42), used for the English #181'))
KEYS.append(keyrow(libpairs(35), 'System 18800803 (T35); z = b added for #154'))
KEYS.append(keyrow(sorted([('a', 's'), ('b', 'p'), ('d', 'i'), ('e', 'n'), ('g', 't'), ('h', 'r'), ('i', 'o'), ('j', 'u'), ('k', 'v'), ('l', 'e'), ('n', 'c'), ('p', 'm'), ('r', 'a'), ('s', 'l'), ('t', 'd'), ('v', 'g'), ('x', 'j')]),
                   'ANONYME, 1 July 1881 (#183): substitution recovered here', 'Only the letters that occur are known.'))

# ---------------- readings table ----------------
def rtable(ids):
    out = ['<table class="t rd"><tr><th>#</th><th>notice</th><th>transcription</th><th>reading</th></tr>']
    for i in sorted(ids, key=lambda k: R[k]['date']):
        r = R[i]; f = RD[i]
        badge = '<span class="b ok">solved</span>' if f[1] == 'solved' else '<span class="b pa">partial</span>'
        out.append(f'<tr id="n{i}"><td class="n">{i}</td><td class="nt"><a href="{orig(i)}" title="original image on apprendre-en-ligne.net"><img loading="lazy" src="{imgp(i)}" alt="notice {i}"></a>'
                   f'<div class="small muted">{r["date"]} · {E(r["sig"] or "—")} · <span class="mono">{E(mid(i))}</span></div></td>'
                   f'<td class="mono small">{E(r["text"])}</td><td>{badge} <span class="rdg">{f[3]}</span><div class="small muted">{E(f[2])}</div>'
                   + (f'<div class="small muted">{E(f[4])}</div>' if f[4] else '') + '</td></tr>')
    out.append('</table>')
    return '\n'.join(out)
RSEC = []
for gid, title, ids, txt in GROUPS:
    RSEC.append(f'<h3 id="g-{gid}">{E(title)}</h3>' + (f'<p>{E(txt)}</p>' if txt else '') + rtable(ids))

# ---------------- remaining families ----------------
fam = defaultdict(list)
for i, f in CL.items():
    if f[4] in ('code', 'cipher', 'plain'): fam[(f[4], f[5])].append(i)
FAMNOTE = {
    'MIG / BMA: French text with digit runs made of 1, 5, 9 (private code, 1887-1890)': 'Readable French with runs such as 111155599111 or 3.1559; the digit runs are a private code (only three digits, varying lengths). Needs the correspondents\' convention.',
    'B4 / M9: codebook groups g2, n8, c9 … signed M1 (1888-1892)': 'Abbreviated French with letter+digit groups (g2, n8, m8, c9 …) and fixed words (ami, lux, ancre, ciel, Meudon). A codebook shared by the two writers; context gives guesses only (n8 closes almost every notice).',
    'V 1896: artificial code words (abo, larpo, frada …), first word a counter': 'Each notice starts with a counter word (Abo, Aco, Ado, Afo, Ago, Ajo …) and continues with invented words built from fixed stems (lar-, dri-, fra-, gal-, mi-, fle-) plus a final letter. A codebook, not a cipher.',
    'P … C. 1896: artificial code words (acaro, ibis, guro …)': 'Same style as V: invented code words (acaro, ibis, guro, cosio, corno) inside French, signed C.',
    '13 (1894-1900): telegraphic abbreviations with recurring two-letter code words': 'Mostly readable abbreviated French (enfin, préf, reg, souf) with recurring two-letter groups (by, ad, ba, yx) that behave like code words.',
    'page,line word code (Nov. 1892 - May 1893), unsigned': '47 notices of pairs such as 271,16 or 228,5 (page ≤ 391, line ≤ 56) mixed with French; one pair stands for one word of a book shared by the correspondents. Needs the book.',
    '5-digit dictionary code (page × 100 + entry), 1879 and 1886': 'Five-digit groups (01026, 13720, 38101 …) shared by the 5225 / 444 notices of 1879 and the 90 / 77 notices of 1886; numbers rise with alphabetical order like a dictionary. Needs the dictionary.',
}
FSEC = ['<table class="t"><tr><th>category</th><th>family</th><th>notices</th><th>dates</th><th>example</th></tr>']
for (c, f), ids in sorted(fam.items(), key=lambda kv: (-len(kv[1]))):
    ids.sort(); ex = ids[0]
    d0, d1 = R[ids[0]]['date'], R[ids[-1]]['date']
    links = ' '.join(f'<a href="#" onclick="return showN({i})">{i}</a>' for i in ids[:40]) + (' …' if len(ids) > 40 else '')
    FSEC.append(f'<tr><td><span class="b {c}">{c}</span></td><td>{E(f)}<div class="small muted">{E(FAMNOTE.get(f, ""))}</div></td><td class="n">{len(ids)}<div class="small">{links}</div></td>'
                f'<td class="small">{d0[:7]} – {d1[:7]}</td><td class="mono small">{E(R[ex]["text"][:110])}</td></tr>')
FSEC.append('</table>')

# ---------------- data for browser / decoder ----------------
GT = {i: g[1] for g in GROUPS for i in g[2]}
DATA = []
for i in sorted(R):
    r = R[i]; f = CL[i]; rd = RD.get(i)
    DATA.append(dict(i=i, d=r['date'], s=r['sig'], t=r['text'], o=r['notes'], c=f[4], f=GT.get(i, f[5]), img=imgp(i), u=orig(i), id=mid(i),
                     r=rd[3] if rd else '', y=rd[2] if rd else ''))
TABLES = []
for k, t in enumerate(lib):
    sig = ', '.join(sorted(t['sigs'], key=lambda s: -t['sigs'][s])[:4]) or '(no signature)'
    pairs = [[c, p] for c, p in t['pairs']]
    if k == 47: pairs += [['p', 'h'], ['t', 'y']]
    if k == 67: pairs += [['0', 'n']]
    if k == 35: pairs += [['z', 'b']]
    TABLES.append(dict(k=k, n=f'T{k} · {sig} · {t["first"][:4]}', p=pairs))
TABLES.append(dict(k=200, n='ANONYME 1881 (solved here)', p=[[c, p] for c, p in [('a', 's'), ('b', 'p'), ('d', 'i'), ('e', 'n'), ('g', 't'), ('h', 'r'), ('i', 'o'), ('j', 'u'), ('k', 'v'), ('l', 'e'), ('n', 'c'), ('p', 'm'), ('r', 'a'), ('s', 'l'), ('t', 'd'), ('v', 'g'), ('x', 'j')]]))
def js(o): return json.dumps(o, ensure_ascii=False).replace('</', '<\\/')

nread = nsolved + npart
TOC = [('summary', 'Summary'), ('source', 'Source and conventions'), ('readings', 'Readings'), ('keys', 'Key tables'),
       ('browser', 'Notice browser (visualizer)'), ('codec', 'Encoder / decoder'), ('remaining', 'What is left'),
       ('method', 'How it was done'), ('files', 'Files'), ('credits', 'Credits and sources')]
catrow = ''.join(f'<div class="stat {c}"><div class="v">{v}</div><div class="k">{lab}</div></div>' for c, v, lab in (
    ('solved', nsolved, 'read in full'), ('partial', npart, 'read in part'), ('plain', cat['plain'], 'no cipher (abbreviations)'),
    ('code', cat['code'], 'codebook / book / dictionary code'), ('cipher', cat['cipher'], 'cipher, still unbroken')))

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Le Figaro personal ads, 1875–1900: the undeciphered notices</title>
<style>
:root{{--bg:#fbfaf7;--panel:#fff;--ink:#1f2328;--muted:#667085;--line:#e5e1d8;--soft:#f3f0e8;--accent:#2f6b55;--blue:#2a6f97;
--good:#2f7d4f;--good-soft:#e1f1e7;--warn:#a16207;--warn-soft:#fbefd0;--bad:#b42318;--bad-soft:#fde4e1;--mono:ui-monospace,"SF Mono",Menlo,Consolas,monospace}}
@media (prefers-color-scheme:dark){{:root{{--bg:#14171a;--panel:#1b1f23;--ink:#e6e8ea;--muted:#9aa4af;--line:#2c333a;--soft:#22272c;--accent:#7cc4a6;
--blue:#6db3dc;--good:#6cc08b;--good-soft:#1c3025;--warn:#e0b050;--warn-soft:#3a3018;--bad:#f0857a;--bad-soft:#3a1f1c}}}}
*{{box-sizing:border-box}}
body{{margin:0;background:var(--bg);color:var(--ink);font:15px/1.55 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Helvetica,Arial,sans-serif}}
header,main{{max-width:1180px;margin:0 auto;padding:0 22px}} header{{padding-top:26px}}
h1{{font-size:26px;margin:0 0 4px;letter-spacing:-.01em}} h2{{font-size:21px;margin:0 0 8px}} h3{{font-size:16px;margin:22px 0 6px}}
section{{margin-top:40px}} a{{color:var(--blue)}} .sub{{color:var(--muted);font-size:14px}}
nav.toc{{margin-top:12px;font-size:13.5px}} nav.toc a{{margin-right:12px}}
.muted{{color:var(--muted)}} .small{{font-size:12.5px}} .mono{{font-family:var(--mono)}}
code{{font-family:var(--mono);background:var(--soft);padding:1px 5px;border-radius:4px;font-size:13px}}
.note{{background:var(--warn-soft);border-left:4px solid var(--warn);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}}
.okn{{background:var(--good-soft);border-left:4px solid var(--good);padding:8px 12px;border-radius:4px;font-size:14px;margin:12px 0}}
table.t{{border-collapse:collapse;width:100%;background:var(--panel);border:1px solid var(--line);font-size:14px}}
table.t th,table.t td{{padding:5px 9px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}}
table.t th{{background:var(--soft);font-size:12px;color:var(--muted);text-transform:uppercase;letter-spacing:.03em}}
td.n{{text-align:right;font-family:var(--mono)}}
table.rd td.nt{{width:330px}} table.rd td.nt img{{max-width:320px;max-height:150px;border:1px solid var(--line);border-radius:4px;background:#fff}}
.rdg{{font:italic 15.5px/1.45 Georgia,serif}}
.b{{display:inline-block;font-size:11px;font-weight:600;border-radius:4px;padding:0 6px;border:1px solid}}
.b.ok,.b.solved{{color:var(--good);background:var(--good-soft)}} .b.pa,.b.partial{{color:var(--warn);background:var(--warn-soft)}}
.b.code{{color:var(--blue);background:var(--soft)}} .b.cipher{{color:var(--bad);background:var(--bad-soft)}} .b.plain{{color:var(--muted);background:var(--soft)}}
.stats{{display:flex;flex-wrap:wrap;gap:10px;margin:14px 0}} .stat{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:8px 14px;min-width:150px}}
.stat .v{{font-size:24px;font-weight:700}} .stat .k{{font-size:12.5px;color:var(--muted)}}
.stat.solved .v{{color:var(--good)}} .stat.partial .v{{color:var(--warn)}} .stat.cipher .v{{color:var(--bad)}} .stat.code .v{{color:var(--blue)}}
.kt{{overflow-x:auto}} table.key{{border-collapse:collapse;font:13px var(--mono);background:var(--panel)}}
table.key td,table.key th{{border:1px solid var(--line);padding:2px 5px;text-align:center;min-width:20px}} table.key th{{background:var(--soft)}}
table.key td.lab{{text-align:left;white-space:nowrap;font-family:inherit;font-size:12px;color:var(--muted);background:var(--soft)}}
.hero{{background:var(--panel);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin-top:16px}}
.hero ul{{margin:6px 0 0 18px;padding:0}}
.br{{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:18px;align-items:start}}
@media (max-width:900px){{.br{{grid-template-columns:1fr}}}}
.list{{max-height:620px;overflow:auto;border:1px solid var(--line);border-radius:8px;background:var(--panel)}}
.list table{{border:0}} .list tr{{cursor:pointer}} .list tr:hover td{{background:var(--soft)}} .list tr.sel td{{background:var(--warn-soft)}}
.det{{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:12px 14px;position:sticky;top:10px}}
.det img{{max-width:100%;border:1px solid var(--line);border-radius:6px;background:#fff}}
.ctl{{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}}
#ffam{{max-width:420px}} .list td.small{{white-space:nowrap}}
select,input[type=text],input[type=number]{{font:inherit;font-size:13px;padding:4px 6px;border:1px solid var(--line);border-radius:6px;background:var(--panel);color:var(--ink)}}
textarea{{width:100%;min-height:80px;font:14px var(--mono);background:var(--panel);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px}}
button{{font:inherit;font-size:13px;padding:4px 10px;border-radius:6px;border:1px solid var(--line);background:var(--panel);color:var(--ink);cursor:pointer}}
.out{{font:14px/1.5 var(--mono);white-space:pre-wrap;background:var(--soft);border-radius:6px;padding:8px 10px;min-height:40px}}
</style>
</head>
<body>
<header>
<h1>Le Figaro personal ads, 1875–1900: the undeciphered notices</h1>
<div class="sub">Didier Müller's database of the enciphered “petites annonces” of <i>Le Figaro</i> lists {stats["total"]} notices; {stats["uns"]} still carried the “undeciphered” envelope on 14 December 2026. All {stats["uns"]} were transcribed, sorted and attacked here.</div>
<nav class="toc">{''.join(f'<a href="#{a}">{E(b)}</a>' for a, b in TOC)}</nav>
</header>
<main>
<section id="summary">
<h2>Summary</h2>
<div class="stats">{catrow}</div>
<div class="hero">
<b>{nread} of the {stats["uns"]} open notices now have a reading</b> ({nsolved} complete, {npart} partial). The rest are sorted by family: {cat["plain"]} are not ciphers at all (abbreviated French, Italian), {cat["code"]} use a codebook, a dictionary or a book shared by the correspondents (they cannot be read without that document), and {cat["cipher"]} are ciphers that are still unbroken.
<ul>
<li><b>Known keys, unnoticed uses.</b> Most new readings come from keys Müller had already recovered for other notices: the DIA/DJA digit table with its comma rule (12 notices), the C. H. / V. E. Vigenère CEAD (10), the November 1881 ZZ table (5), the 1879 and 1876 R alphabets (3), and Müller's reversed alphabet T18.</li>
<li><b>Simple shifts on the 25-letter alphabet</b> (no W), often applied to only two or three words, account for 13 more, including Albert's appointment rue Taitbout (1879) and the Rarécourt / Clermont-en-Argonne notice (1898).</li>
<li><b>Two new systems:</b> the ANONYME notice of 1 July 1881 is a substitution solved from scratch; the “25.” series of 1894 is the Vigenère CD with frequent slips.</li>
<li>Every reading below follows Müller's conventions: <u>u</u> = wrong cipher letter corrected, [ ] = letters missing in the original, ?…? = not understood, <s>s</s> = superfluous letter.</li>
</ul>
</div>
<div class="note">The readings are offered for checking against Müller's database. Submissions go to Didier Müller by e-mail, with the image name (e.g. <span class="mono">18810701-ANONYME</span>) as subject, as explained on his site. Nothing has been submitted from here.</div>
</section>

<section id="source">
<h2>Source and conventions</h2>
<p>Didier Müller (apprendre-en-ligne.net) collects the coded personal advertisements published in <i>Le Figaro</i> between 1875 and 1900, with images, his decipherments, the keys he found and the names of the codebreakers: <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/index.php">apprendre-en-ligne.net/crypto/Figaro</a>. The button “Afficher les petites annonces” lists all notices; an envelope icon marks those still undeciphered. Snapshot used here (14 December 2026): {stats["total"]} notices, {stats["dec"]} deciphered, {stats["uns"]} with the envelope. The {stats["dec"]} solved notices supplied 101 distinct substitution tables and a corpus of Figaro plaintext used for scoring.</p>
<p>Transcription: every one of the {stats["uns"]} images was read by eye, at 2-3× magnification. In the transcription, “ / ” is a line break, ¿ an illegible character, {{a|b}} an ambiguous reading and -|- a printed cross. The {stats["uns"]} lines are in <a href="data/transcription_all.tsv">data/transcription_all.tsv</a>; each is also shown with its image in the <a href="#browser">notice browser</a>.</p>
</section>

<section id="readings">
<h2>Readings ({nread} notices)</h2>
<p>Grouped by system. Click an image to open the original on Müller's site. Notice numbers (#) are positions in the list of {stats["uns"]} undeciphered notices, in date order.</p>
{''.join(RSEC)}
</section>

<section id="keys">
<h2>Key tables</h2>
<p>Complete tables for every system used above. Library numbers (T29 …) refer to <a href="data/table_library.json">data/table_library.json</a>, the 101 distinct tables extracted from Müller's solved notices.</p>
{''.join(KEYS)}
</section>

<section id="browser">
<h2>Notice browser (visualizer)</h2>
<p>All {stats["uns"]} undeciphered notices with image, transcription, category and reading. Select a notice, then pick a key to see the transcription decoded with it.</p>
<div class="ctl">
<select id="fcat"><option value="">all categories</option><option>solved</option><option>partial</option><option>plain</option><option>code</option><option>cipher</option></select>
<select id="ffam"><option value="">all families</option></select>
<input type="text" id="fq" placeholder="search text, signature, date" size="28">
<span id="fcount" class="small muted"></span>
</div>
<div class="br">
<div class="list"><table class="t" id="blist"></table></div>
<div class="det" id="bdet"><span class="muted">Select a notice.</span></div>
</div>
</section>

<section id="codec">
<h2>Encoder / decoder</h2>
<div class="ctl">
<select id="cm">
<option value="table">substitution table</option><option value="t29">DIA / DJA digits (comma rule)</option>
<option value="vig">Vigenère</option><option value="caesar">Caesar shift</option><option value="atbash">reversed alphabet (Atbash)</option>
<option value="rev">write each word backwards</option></select>
<select id="ct"></select>
<span id="cpar"><label>key / shift <input type="text" id="ck" value="CEAD" size="8"></label>
<label><select id="ca"><option value="25">25 letters (no W)</option><option value="26">26 letters</option></select></label></span>
</div>
<textarea id="cin">Gvr fth flpht dyhe xql, qy uhtdk xthu sglphg.</textarea>
<div class="ctl"><button onclick="runC(-1)">decode</button><button onclick="runC(1)">encode</button><span class="small muted">Vigenère, Caesar and Atbash keep punctuation and restart nothing; the 1894 example above needs key CD.</span></div>
<div class="out" id="cout"></div>
</section>

<section id="remaining">
<h2>What is left</h2>
<p>Notices without a reading, by family (categories: <span class="b plain">plain</span> no cipher, <span class="b code">code</span> needs a codebook / dictionary / book, <span class="b cipher">cipher</span> unbroken). Numbers open the notice in the browser.</p>
{''.join(FSEC)}
</section>

<section id="method">
<h2>How it was done</h2>
<ol>
<li><b>Data.</b> The full list was downloaded from Müller's database (one POST to <span class="mono">annonces.php</span>), parsed into {stats["total"]} records, and the {stats["uns"]} undeciphered images fetched. The solved notices gave 101 substitution tables and about 3,000 plaintexts.</li>
<li><b>Transcription.</b> All {stats["uns"]} images transcribed by eye (Claude and four Claude sub-agents, each image zoomed), with doubtful characters marked.</li>
<li><b>Language models.</b> Character 4-gram models from French books plus the Figaro plaintexts (with and without word breaks); English, Spanish, Italian, German and Portuguese models for the foreign notices.</li>
<li><b>Screens.</b> Every notice was decoded with every library table (and its inverse), every Caesar shift and reversed alphabet on 25 and 26 letters, and with word reversal; results were scored by dictionary coverage and by the language model, once word by word and once with all cipher groups joined (this catches the false word divisions of the R notices and the comma digits of DIA/DJA).</li>
<li><b>Vigenère.</b> Müller's Vigenère keys (CEAD, ECAD, BCD, CD) were tried with a Viterbi decoder that allows the key position to jump at a penalty, and a periodic Vigenère search (periods 1-8) was run on every notice with 15 or more cipher letters.</li>
<li><b>From scratch.</b> Simulated-annealing substitution solvers (simple and homophonic, with nulls) and a transposition brute force (rail fence, columnar up to width 8) were run on the longer unbroken letter ciphers; the ANONYME notice fell this way.</li>
<li><b>Checks.</b> Each hit was re-read on the image before being accepted; readings keep Müller's marks for every corrected or missing letter. Planted ciphers of the same length were solved by the same tools before relying on them.</li>
</ol>
</section>

<section id="files">
<h2>Files</h2>
<ul>
<li><a href="data/transcription_all.tsv">data/transcription_all.tsv</a>: transcription of the {stats["uns"]} notices (idx, date, signature, text, notes); per-batch files in <a href="data/transcriptions/">data/transcriptions/</a>.</li>
<li><a href="results/readings.tsv">results/readings.tsv</a>: the {nread} readings with system and notes; <a href="results/classes.tsv">results/classes.tsv</a>: category and family of every notice.</li>
<li><a href="data/table_library.json">data/table_library.json</a>: the 101 tables from Müller's solved notices; <a href="data/notices.json">data/notices.json</a>: the whole database as parsed.</li>
<li>Screens: <a href="results/screen.tsv">screen.tsv</a>, <a href="results/screen_nosp.tsv">screen_nosp.tsv</a>, <a href="results/vigscan.tsv">vigscan.tsv</a>, <a href="results/vigall.tsv">vigall.tsv</a>.</li>
<li>Scripts in <a href="work/">work/</a>: <span class="mono">parse_db.py</span>, <span class="mono">screen.py</span>, <span class="mono">screen_nosp.py</span>, <span class="mono">vigdp.py</span>, <span class="mono">vigscan.py</span>, <span class="mono">dec29.py</span>, <span class="mono">dec.py</span>, <span class="mono">solve.py</span> + <span class="mono">gsa.c</span>, <span class="mono">transp.py</span>, <span class="mono">build_classes.py</span>, <span class="mono">build_report.py</span> (this page).</li>
</ul>
</section>

<section id="credits">
<h2>Credits and sources</h2>
<ul>
<li><b>Didier Müller</b> built and maintains the database, transcribed and deciphered most of the {stats["dec"]} solved notices, and recovered the keys reused here: <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/index.php">apprendre-en-ligne.net/crypto/Figaro</a> (systems: <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/codes.php">codes.php</a>; codebreakers: <a href="https://www.apprendre-en-ligne.net/crypto/Figaro/casseurs.php">casseurs.php</a>).</li>
<li>Codebreakers credited in the database (12.12.2026): Didier Müller, Maximilian Bärtl, Daniel Navarro Leiva, Andrew Epstein, Julien Cavillon, Marcin Slusarek, Maksym Sniezhko, Pierre-Yves Chansigaud, Noah Ohrner, Jacob Glickman, Audrey Parrot, David Oranchak, Anxo Fandiño, Max Matta Flores, Ashton Allen, Mikael Hammarlind, Mark van de Beek, Vijay. Their solutions supplied the tables and plaintext corpus.</li>
<li>Images of the notices: <i>Le Figaro</i>, 1875–1900, as reproduced on Müller's site.</li>
<li>Transcription, screening and the readings on this page: Claude (Anthropic), for David Oranchak's misc-crypto-mysteries collection.</li>
</ul>
</section>
</main>
<script>
const D={js(DATA)};
const TB={js(TABLES)};
const A25='abcdefghijklmnopqrstuvxyz', A26='abcdefghijklmnopqrstuvwxyz';
const esc=s=>s.replace(/[&<>]/g,c=>({{'&':'&amp;','<':'&lt;','>':'&gt;'}}[c]));
function mapOf(t,inv){{const m={{}};for(const [c,p0] of t.p){{let p=(p0||'').toLowerCase().split('/')[0].split(',')[0];if(p==='nulle')p='';if(inv){{if(p.length===1&&!(p in m))m[p]=c.toLowerCase();}}else m[c.toLowerCase()]=p;}}return m;}}
function isNum(t){{return t.p.some(([c])=>/^\\d\\d+$/.test(c));}}
function decTable(s,t){{
  if(isNum(t)){{const m=mapOf(t,false);return s.replace(/\\d+(?:\\.\\d+)*/g,g=>g.split('.').map(x=>m[x]!==undefined?m[x]:'?').join(''));}}
  const m=mapOf(t,false);const multi=Object.keys(m).filter(k=>k.length>1).sort((a,b)=>b.length-a.length);let o='';
  for(let i=0;i<s.length;){{let hit=null;for(const k of multi)if(s.substr(i,k.length).toLowerCase()===k){{hit=k;break;}}
    if(hit){{o+=m[hit];i+=hit.length;continue;}}const c=s[i],l=c.toLowerCase();o+=(l in m)?(c!==l?m[l].toUpperCase():m[l]):c;i++;}}return o;}}
function encTable(s,t){{const m=mapOf(t,true);return s.split('').map(c=>{{const l=c.toLowerCase();return (l in m)?m[l]:c;}}).join('');}}
const T29={{'0':'r','1':'e','1,':'v','2':'t','2,':'l','3':'n','3,':'h','4':'c','4,':'y','5':'i','5,':'x','6':'u','6,':'f','7':'d','7,':'p','8':'o','8,':'j','9':'b','9,':'q','d':'m','e':'g','i':'z','j':'s','n':'a'}};
function dec29(s){{let o='';for(let i=0;i<s.length;i++){{const c=s[i];if(/\\d/.test(c)&&s[i+1]===','&&T29[c+',']){{o+=T29[c+','];i++;continue;}}
  o+=(/\\d/.test(c)||(c in T29))?T29[c]:c;}}return o;}}
function enc29(s){{const inv={{}};for(const [k,v] of Object.entries(T29))if(!(v in inv))inv[v]=k;return s.toLowerCase().split('').map(c=>inv[c]!==undefined?inv[c]:c).join('');}}
function shiftText(s,al,f){{let j=0;return s.split('').map(c=>{{const l=c.toLowerCase(),i=al.indexOf(l);if(i<0)return c;const r=al[((i+f(j++))%al.length+al.length)%al.length];return c!==l?r.toUpperCase():r;}}).join('');}}
function runC(dir){{
  const m=document.getElementById('cm').value,s=document.getElementById('cin').value,al=document.getElementById('ca').value==='25'?A25:A26,k=document.getElementById('ck').value.trim();let o='';
  if(m==='table'){{const t=TB[+document.getElementById('ct').value];o=dir<0?decTable(s,t):encTable(s,t);}}
  else if(m==='t29')o=dir<0?dec29(s):enc29(s);
  else if(m==='caesar'){{const n=parseInt(k)||0;o=shiftText(s,al,()=>dir*n);}}
  else if(m==='vig'){{const ks=k.toLowerCase().split('').filter(c=>al.includes(c)).map(c=>al.indexOf(c));if(!ks.length){{o='key?';}}else o=shiftText(s,al,j=>dir*ks[j%ks.length]);}}
  else if(m==='atbash')o=s.split('').map(c=>{{const l=c.toLowerCase(),i=al.indexOf(l);if(i<0)return c;const r=al[al.length-1-i];return c!==l?r.toUpperCase():r;}}).join('');
  else if(m==='rev')o=s.replace(/[A-Za-zÀ-ÿ']+/g,w=>w.split('').reverse().join(''));
  document.getElementById('cout').textContent=o;}}
function fillTables(sel){{sel.innerHTML=TB.map((t,i)=>`<option value="${{i}}">${{esc(t.n)}}</option>`).join('');}}
fillTables(document.getElementById('ct'));document.getElementById('ct').value=29;
document.getElementById('cm').onchange=()=>{{const m=document.getElementById('cm').value;document.getElementById('ct').style.display=m==='table'?'':'none';
  document.getElementById('cpar').style.display=(m==='vig'||m==='caesar'||m==='atbash')?'':'none';}};
document.getElementById('cm').value='vig';document.getElementById('ck').value='CD';document.getElementById('cm').onchange();
// browser
const fams=[...new Set(D.map(x=>x.f))].sort();document.getElementById('ffam').innerHTML+=fams.map(f=>`<option>${{esc(f)}}</option>`).join('');
let cur=null;
function renderList(){{const c=document.getElementById('fcat').value,f=document.getElementById('ffam').value,q=document.getElementById('fq').value.toLowerCase();
  const rows=D.filter(x=>(!c||x.c===c)&&(!f||x.f===f)&&(!q||(x.t+' '+x.s+' '+x.d+' '+x.r+' '+x.id).toLowerCase().includes(q)));
  document.getElementById('fcount').textContent=rows.length+' notices';
  document.getElementById('blist').innerHTML='<tr><th>#</th><th>date</th><th>sig</th><th></th><th>transcription</th></tr>'+rows.map(x=>`<tr id="r${{x.i}}" onclick="showN(${{x.i}},true)"${{x.i===cur?' class="sel"':''}}><td class="n">${{x.i}}</td><td class="small">${{x.d}}</td><td class="small">${{esc(x.s||'')}}</td><td><span class="b ${{x.c}}">${{x.c}}</span></td><td class="mono small">${{esc(x.t.slice(0,90))}}</td></tr>`).join('');}}
function showN(i,stay){{const x=D.find(y=>y.i===i);if(!x)return false;cur=i;
  if(!stay){{document.getElementById('fcat').value='';document.getElementById('ffam').value='';document.getElementById('fq').value='';renderList();location.hash='browser';}}
  document.querySelectorAll('#blist tr.sel').forEach(r=>r.classList.remove('sel'));const r=document.getElementById('r'+i);if(r){{r.classList.add('sel');}}
  const opts='<option value="">decode with …</option><option value="t29">DIA/DJA digits</option>'+TB.map((t,k)=>`<option value="t${{k}}">${{esc(t.n)}}</option>`).join('')+
    [...Array(24).keys()].map(k=>`<option value="c25_${{k+1}}">undo Caesar +${{k+1}} (25 letters)</option>`).join('')+[...Array(25).keys()].map(k=>`<option value="c26_${{k+1}}">undo Caesar +${{k+1}} (26 letters)</option>`).join('')+
    '<option value="a25">reversed 25-letter alphabet</option><option value="a26">Atbash 26</option><option value="vCEAD">Vigenère CEAD (25)</option><option value="vCD">Vigenère CD (25)</option><option value="rev">words backwards</option>';
  document.getElementById('bdet').innerHTML=`<div class="small muted">#${{x.i}} · ${{x.d}} · ${{esc(x.s||'—')}} · <span class="mono">${{esc(x.id)}}</span> · <a href="${{x.u}}">original</a></div>
   <a href="${{x.img}}"><img src="${{x.img}}" alt="notice ${{x.i}}"></a>
   <div class="mono" style="margin-top:8px">${{esc(x.t)}}</div>${{x.o?`<div class="small muted">${{esc(x.o)}}</div>`:''}}
   <div style="margin-top:6px"><span class="b ${{x.c}}">${{x.c}}</span> <span class="small">${{esc(x.f)}}</span></div>
   ${{x.r?`<div class="rdg" style="margin-top:6px">${{x.r}}</div><div class="small muted">${{esc(x.y)}}</div>`:''}}
   <div class="ctl"><select id="dk">${{opts}}</select></div><div class="out" id="dout"></div>`;
  document.getElementById('dk').onchange=()=>{{const v=document.getElementById('dk').value,s=x.t;let o='';
    if(!v)o='';else if(v==='t29')o=dec29(s);else if(v[0]==='t')o=decTable(s,TB[+v.slice(1)]);
    else if(v.startsWith('c25_'))o=shiftText(s,A25,()=>-(+v.slice(4)));else if(v.startsWith('c26_'))o=shiftText(s,A26,()=>-(+v.slice(4)));
    else if(v==='a25'||v==='a26'){{const al=v==='a25'?A25:A26;o=s.split('').map(c=>{{const l=c.toLowerCase(),i=al.indexOf(l);if(i<0)return c;return al[al.length-1-i];}}).join('');}}
    else if(v[0]==='v'){{const ks=v.slice(1).toLowerCase().split('').map(c=>A25.indexOf(c));o=shiftText(s,A25,j=>-ks[j%ks.length]);}}
    else if(v==='rev')o=s.replace(/[A-Za-zÀ-ÿ']+/g,w=>w.split('').reverse().join(''));
    document.getElementById('dout').textContent=o;}};
  if(!stay)setTimeout(()=>{{const r2=document.getElementById('r'+i);if(r2)r2.scrollIntoView({{block:'center'}});}},50);
  return false;}}
['fcat','ffam'].forEach(id=>document.getElementById(id).onchange=renderList);document.getElementById('fq').oninput=renderList;
renderList();
</script>
</body>
</html>
'''
open('index.html', 'w').write(page)
print('index.html', len(page), 'bytes;', nsolved, 'solved', npart, 'partial;', dict(cat))
