"""Build ../index.html from template.html, sigaba.js, page.js and the result files in ../results/."""
import json, os, html, base64

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RES = os.path.join(ROOT, 'results')
rd = lambda p: open(os.path.join(HERE, p)).read()
CT = open(os.path.join(ROOT, 'files', 'ciphertext.txt')).read().strip()
KPT = open(os.path.join(ROOT, 'files', 'known_plaintext.txt')).read().strip()
SOL = json.load(open(os.path.join(RES, 'solution.json'))) if os.path.exists(os.path.join(RES, 'solution.json')) else None
HIST = json.load(open(os.path.join(RES, 'phase1_hist.json'))) if os.path.exists(os.path.join(RES, 'phase1_hist.json')) else None
STATS = json.load(open(os.path.join(RES, 'search_stats.json'))) if os.path.exists(os.path.join(RES, 'search_stats.json')) else {}
TOP = [l.split() for l in open(os.path.join(RES, 'phase1_top.txt'))] if os.path.exists(os.path.join(RES, 'phase1_top.txt')) else []
E = html.escape

WIR = ["YCHLQSUGBDIXNZKERPVJTAWFOM", "INPXBWETGUYSAOCHVLDMQKZJFR", "WNDRIOZPTAXHFJYQBMSVEKUCGL",
       "TZGHOBKRVUXLQDMPNFWCJYEIAS", "YWTAHRQJVLCEXUNGBIPZMSDFOK", "QSLRBTEKOGAICFWYVMHJNXZUDP",
       "CHJDQIGNBSAKVTUOXFWLEPRMZY", "CDFAJXTIMNBEQHSUGRYLWZKVPO", "XHFESZDNRBCGKQIJLTVMUOYAPW",
       "EZJQXMOGYTCSFRIUPVNADLHWBK"]
IDXW = [[7, 5, 9, 1, 4, 8, 2, 6, 3, 0], [3, 8, 1, 0, 5, 9, 2, 7, 6, 4], [4, 0, 8, 6, 1, 5, 3, 2, 9, 7],
        [3, 9, 8, 0, 5, 2, 6, 1, 7, 4], [6, 4, 9, 7, 1, 3, 5, 2, 8, 0]]

def tup_of_cfg(cfg):
    from itertools import permutations
    tu = cfg // 32; o = cfg % 32
    t = list(permutations(range(10), 5))[tu]
    return ''.join('%d%s' % (t[i], 'R' if o >> i & 1 else 'N') for i in range(5))

def parse_key(k):
    return dict(cr=[int(k[2 * i]) for i in range(5)], crev=[k[2 * i + 1] for i in range(5)],
                kr=[int(k[10 + 2 * i]) for i in range(5)], krev=[k[11 + 2 * i] for i in range(5)],
                ir=[int(k[20 + i]) for i in range(5)], cp=list(k[25:30]), kp=list(k[30:35]), ip=list(k[35:40]))

solved = bool(SOL and SOL.get('solved'))
body = []
A = body.append

b64 = lambda s: base64.b64encode(s.encode('utf-8')).decode('ascii')
SP_BUTTON = {'solution': 'Show solution…', 'method': 'Show method…'}

def spoiler(kind, what, inner):
    """Hide inner HTML behind a button that asks for confirmation (page.js).
    The HTML is stored base64-encoded, so it is not in the page text or in search indexes."""
    return ('<div class="spoiler" data-kind="%s" data-payload="%s"><div class="sp-cover">'
            '<span class="sp-tag">Spoiler: %s</span><span class="sp-what">Hidden: %s.</span>'
            '<button type="button" class="sp-btn">%s</button></div></div>') % (kind, b64(inner), kind, E(what), SP_BUTTON[kind])

# ---------------- result ----------------
A('<section id="result"><h2>Result</h2>')
if solved:
    pt = SOL['plaintext']
    A('<p>The full key was recovered from the 100 known letters alone. It decrypts the other 100 letters into clear English, and that text contains the answer.</p>')
    A('<div class="note">MysteryTwister challenges normally ask that solutions stay off the public web, so that later solvers still have a puzzle. '
      'On this page the plaintext, the answer, the key and the method are hidden behind spoiler buttons. Each button asks before it shows anything.</div>')
    inner = []
    inner.append('<p>The new text says the solution is the part between the X\'s, so the answer to enter is <b class="mono">%s</b>, spelled-out digits 4 6 1 9 4 5 6 1 7 1 4.</p>' % E(SOL['solution_word']))
    inner.append('<div class="prose"><span class="known">%s</span><span class="new">%s</span></div>' % (E(SOL['plaintext_spaced_known']), E(SOL['plaintext_spaced_new'])))
    inner.append('<p class="small muted">Grey: the 100 letters given in the challenge. Bold: the 100 letters recovered here. Word breaks and punctuation were added by hand; the machine text has neither (raw text below).</p>')
    inner.append('<pre>%s</pre>' % E('\n'.join(pt[i:i + 50] for i in range(0, len(pt), 50))))
    A(spoiler('solution', 'the decrypted plaintext and the answer', ''.join(inner)))
else:
    A('<p>%s</p>' % SOL['verdict'] if SOL else '<p>Search still running.</p>')
A('</section>')

# ---------------- key ----------------
if solved:
    K = parse_key(SOL['key'])
    A('<section id="key"><h2>Key</h2>')
    body_key = []
    A, A_page = body_key.append, A
    A('<p>Key string in the format of the challenge simulator (<code>sigaba.jar -m CSP889 -k …</code>): <code>%s</code></p>' % E(SOL['key']))
    A('<div class="two"><div><h3>Cipher bank</h3><table class="t"><tr><th>Slot</th><th>Rotor</th><th>Orientation</th><th>Start</th></tr>')
    for i in range(5):
        A('<tr><td class="n">%d</td><td class="n">%d</td><td>%s</td><td class="m">%s</td></tr>' % (i + 1, K['cr'][i], 'reversed' if K['crev'][i] == 'R' else 'normal', K['cp'][i]))
    A('</table></div><div><h3>Control bank</h3><table class="t"><tr><th>Slot</th><th>Rotor</th><th>Orientation</th><th>Start</th><th>Motion</th></tr>')
    roles = ['fixed', 'slow', 'fast', 'medium', 'fixed']
    for i in range(5):
        A('<tr><td class="n">%d</td><td class="n">%d</td><td>%s</td><td class="m">%s</td><td>%s</td></tr>' % (i + 1, K['kr'][i], 'reversed' if K['krev'][i] == 'R' else 'normal', K['kp'][i], roles[i]))
    A('</table></div></div>')
    A('<h3>Index bank</h3><table class="t" style="max-width:520px"><tr><th>Slot</th><th>Index rotor</th><th>Position</th></tr>')
    for i in range(5):
        A('<tr><td class="n">%d</td><td class="n">%d</td><td class="m">%s</td></tr>' % (i + 1, K['ir'][i], K['ip'][i]))
    A('</table>')
    A('<p class="small">%s</p>' % E(SOL.get('equiv_note', '')))
    A = A_page
    A(spoiler('solution', 'the full key: rotor choice, order and orientation, and all 15 start positions', ''.join(body_key)))
    A('</section>')

# ---------------- challenge ----------------
A('<section id="challenge"><h2>Challenge</h2>')
A('<p><a href="https://mysterytwister.org/challenges/level-3/sigaba-csp-889-part-3">SIGABA CSP-889 — Part 3</a> is a Level III MysteryTwister challenge by Nils Kopal (May 2021). '
  'It is the third of a series. Parts 1 and 2 give away more of the key; Part 3 gives away none of it: '
  '“The rotor selection, order, and orientation, as well as the starting position of the rotors are unknown.” '
  'The challenge supplies a Java simulator (the one that made the ciphertext), a README and a functional description of the machine. The solution is “described in the (unknown) plaintext”.</p>')
A('<h3>Ciphertext (200 letters)</h3><pre>%s</pre>' % '\n'.join(CT[i:i + 50] for i in range(0, 200, 50)))
A('<h3>Known plaintext (first 100 letters)</h3><pre>%s</pre>' % '\n'.join(KPT[i:i + 50] for i in range(0, 100, 50)))
A('<p class="small muted">Both strings were checked letter by letter against the challenge PDF. The known part paraphrases the opening of the Wikipedia article “Cipher”.</p>')
A('<div class="two"><figure><img class="fig" src="img/sigaba_museum_photo.jpg" alt="SIGABA machine on display at the National Cryptologic Museum"><figcaption>SIGABA at the National Cryptologic Museum (photo reproduced in the challenge PDF, source Wikipedia).</figcaption></figure>'
  '<figure><img class="fig" src="img/sigaba_functional_diagram.jpg" alt="Functional diagram of the SIGABA cipher, control and index banks"><figcaption>Functional diagram from <code>sigaba_functional.pdf</code> in the challenge zip.</figcaption></figure></div>')
A('</section>')

# ---------------- machine ----------------
A('<section id="machine"><h2>The machine</h2>')
A('<p>SIGABA has three banks of five rotors. The <b>cipher bank</b> enciphers the letter. Five of the ten 26-letter rotors go there, each in either orientation. '
  'The other five go into the <b>control bank</b>. Every letter, the 889 model feeds current into four control inputs (F, G, H, I). '
  'The control outputs are bundled into 9 groups and pass through the <b>index bank</b>, five fixed 10-contact rotors. Its 10 outputs are paired onto 5 magnets. '
  'Each live magnet steps one cipher rotor, so between 1 and 4 cipher rotors move after each letter.</p>')
A('<p>The control bank itself steps like an odometer: slot 3 is fast and moves every letter. Slot 4 moves when slot 3 shows O. Slot 2 moves when slots 3 and 4 both show O. Slots 1 and 5 never move. '
  'The index bank never moves during a message.</p>')
A('<h3>CSP-889 vs CSP-2900 (as implemented in the challenge simulator)</h3>')
A('<table class="t"><tr><th>Feature</th><th>CSP-889 (this challenge)</th><th>CSP-2900</th></tr>'
  '<tr><td>Live control inputs</td><td>4: F, G, H, I</td><td>6: D, E, F, G, H, I</td></tr>'
  '<tr><td>Control output → index input</td><td>A→9, B→1, C→2, D–E→3, F–H→4, I–K→5, L–O→6, P–T→7, U–Z→8</td><td>A→9, B→1, C→2, D–E→3, F–H→4, I–K→5, L–O→6, <b>P–R unused</b>, S–T→7, <b>U–V→0</b>, W–Z→8</td></tr>'
  '<tr><td>Index output → magnet (cipher slot)</td><td colspan="2">{0,9}→1, {7,8}→2, {5,6}→3, {3,4}→4, {1,2}→5 (same in both)</td></tr>'
  '<tr><td>Cipher rotors stepping per letter</td><td>1 to 4 (30 possible patterns)</td><td>1 to 5</td></tr>'
  '<tr><td>Cipher rotor motion</td><td>all five in the same sense</td><td>slots 2 and 4 step in the opposite sense</td></tr></table>')
A('<h3>Rotor wirings (from <code>Sigaba.java</code>)</h3><div class="scroll"><table class="t"><tr><th>Rotor</th><th>Wiring (A→)</th></tr>')
for i, w in enumerate(WIR):
    A('<tr><td class="n">%d</td><td class="m">%s</td></tr>' % (i, w))
A('</table></div><div class="scroll" style="margin-top:10px"><table class="t"><tr><th>Index rotor</th><th>Wiring (0→ … 9→)</th></tr>')
for i, w in enumerate(IDXW):
    A('<tr><td class="n">%d</td><td class="m">%s</td></tr>' % (i, ' '.join(map(str, w))))
A('</table></div>')
A('<p>Keyspace: 10! × 2<sup>10</sup> rotor choices, orders and orientations, × 26<sup>10</sup> rotor starts, × 5! × 10<sup>5</sup> index settings. That is about 2<sup>95.6</sup>, as the challenge says, though many index settings are equivalent.</p>')
A('</section>')

# ---------------- attack ----------------
A('<section id="attack"><h2>Attack</h2>')
A('<h3>Method</h3>')
A(spoiler('method', 'how the key was found: how the cipher bank was scored, the shortcut for the control bank, and key recovery. '
          'This part does not show the key or the plaintext', rd('attack_text.html')))
A('<h3>The search on this challenge</h3>')
body_run = []
A, A_page = body_run.append, A
A(rd('attack_run_text.html'))
if HIST:
    A('<h3>Phase 1 over all %s cipher-bank configurations</h3>' % format(sum(HIST['counts']) + (1 if HIST.get('mark') else 0), ','))
    A('<div class="chart" id="hist"><div class="tip"></div></div>')
    A('<p class="small muted">%s</p>' % E(HIST['caption']))
if TOP:
    A('<h3>Top of the phase-1 ranking</h3><div class="scroll"><table class="t"><tr><th>Rank</th><th>Cipher bank (slots 1–5)</th><th>Lane</th><th>Score (nats)</th><th>Calibrated log<sub>10</sub> p</th><th>Phase 2</th></tr>')
    for r, row in enumerate(TOP[:12]):
        cfg, raw, lane, lp = int(row[0]), int(row[1]), int(row[2]), float(row[3])
        p2 = row[5] if len(row) > 5 else ''
        A('<tr><td class="n">%d</td><td class="m">%s</td><td class="n">%d</td><td class="n">%.2f</td><td class="n">%.2f</td><td>%s</td></tr>' % (r + 1, tup_of_cfg(cfg), lane, raw / 8, lp, E({'key_found': 'key found', 'no_survivor': 'no survivor', 'not_run': 'not run (search stopped)'}.get(p2, p2))))
    A('</table></div>')
A = A_page
A(spoiler('solution', 'what the search found: the true cipher-bank configuration, the surviving control setting, compute times and the phase-1 ranking', ''.join(body_run)))
A('</section>')

# ---------------- visualizer ----------------
A('<section id="viz"><h2>Visualizer</h2>')
body_viz = []
A, A_page = body_viz.append, A
A('<p>Step through the decryption with the recovered key. Each cell shows the plaintext letter over the cipher letter. The first 100 cells are the known plaintext. '
  'Green rotors step after the current letter. Dashed control rotors move after the current letter.</p>')
A('<div class="strip" id="strip"></div>')
A('<div class="ctrl"><button id="vfirst">|◀</button><button id="vprev">◀</button><button id="vplay">Play</button><button id="vnext">▶</button><button id="vnew">Jump to letter 101</button>'
  '<input type="range" id="vslider" min="0" max="199" value="100" style="flex:1;min-width:200px"></div>')
A('<div class="machine"><div class="bank" id="bankC"></div><div class="bank" id="bankK"></div><div class="bank" id="bankI"></div><div class="paths" id="vpaths"></div></div>')
A = A_page
A(spoiler('solution', 'a letter-by-letter decryption with the recovered key, which shows the plaintext and every rotor setting', ''.join(body_viz)))
A('</section>')

# ---------------- tool ----------------
A('<section id="tool"><h2>Encoder / decoder</h2>')
A('<p>A JavaScript port of the challenge simulator (<code>Sigaba.java</code>). It supports both models. The key format is: 5 cipher rotors and 5 control rotors (digit plus N or R), 5 index rotors, 5 cipher starts, 5 control starts, 5 index starts. '
  'On encryption, spaces become Z, as in the original. The key box starts with the README test key, not the recovered one.</p>')
A('<div class="ctrl"><label>Model <select id="tmodel"><option value="889">CSP-889</option><option value="2900">CSP-2900</option></select></label>'
  '<button id="trand">Random key</button><button id="tct">Load challenge ciphertext</button><button id="tsol">Load challenge + recovered key (spoiler)</button></div>')
A('<label>Key<input type="text" id="tkey"></label><div style="height:8px"></div>')
A('<label>Input<textarea id="tin"></textarea></label>')
A('<div class="ctrl"><button id="tenc">Encrypt</button><button id="tdec">Decrypt</button><label><input type="checkbox" id="tz" checked> show Z as space after decrypting</label><span id="terr" class="small muted"></span></div>')
A('<label>Output<textarea id="tout" readonly></textarea></label>')
A('</section>')

# ---------------- validation ----------------
A('<section id="validation"><h2>Validation</h2>')
FINAL = (SOL or {}).get('final_check_html', '')
A(rd('validation_text.html').replace('{{SIM_CHECK}}', spoiler('method', 'the test of the attack on simulated messages', '<ul>%s</ul>' % rd('validation_sim_text.html'))).replace('{{FINAL_CHECK}}', spoiler('solution', 'the check of the recovered key in the original Java simulator, which shows the key', '<ul>%s</ul>' % FINAL) if FINAL else ''))
A('</section>')

# ---------------- files ----------------
A('<section id="files"><h2>Files</h2>')
A(spoiler('method', 'the list of programs and result files, which describes the attack step by step', rd('files_text.html')))
A('</section>')

# ---------------- sources ----------------
A('<section id="sources"><h2>Sources and credits</h2><ul>'
  '<li>Challenge, ciphertext, Java simulator and functional description: <b>Nils Kopal</b>, “SIGABA CSP-889 — Part 3”, MysteryTwister, May 2021. '
  '<a href="https://mysterytwister.org/challenges/level-3/sigaba-csp-889-part-3">Part 3</a> · <a href="https://mysterytwister.org/challenges/level-3/sigaba-csp-889-part-1">Part 1</a> · <a href="https://mysterytwister.org/challenges/level-3/sigaba-csp-889-part-2">Part 2</a>.</li>'
  '<li><b>George Lasry</b>, “A Practical Meet-in-the-Middle Attack on SIGABA”, HistoCrypt 2019. Source of the earlier MysteryTwister SIGABA series and of the keyspace analysis.</li>'
  '<li>George Lasry, “Cracking SIGABA in less than 24 hours on a consumer PC”, <i>Cryptologia</i>. This is the divide-and-conquer known-plaintext attack this challenge series was built to test. '
  'Read here through the Russian summaries on Habr: <a href="https://habr.com/ru/companies/first/articles/680174/">part 1</a>, <a href="https://habr.com/ru/companies/first/articles/680568/">part 2</a>.</li>'
  '<li>Mark Stamp and Wing On Chan, “SIGABA: Cryptanalysis of the Full Keyspace”, <i>Cryptologia</i> 31(3), 2007.</li>'
  '<li>George Lasry, “Modern Cryptanalysis of Historical Ciphers” (talk slides, November 2019), SIGABA case study.</li>'
  '<li>Museum photo: Wikimedia Commons, via the challenge PDF.</li>'
  '<li>Simulators, attack code and this page: written for this repository. The C and JS simulators are ports of Kopal’s <code>Sigaba.java</code> and were checked against it.</li>'
  '</ul></section>')

page = rd('template.html')
status_line = 'SOLVED: full key and answer recovered (shown below behind spoiler buttons)' if solved else (SOL['status_line'] if SOL else 'Search in progress')
page = page.replace('{{STATUS_SHORT}}', 'solved' if solved else 'unsolved').replace('{{STATUS_CLASS}}', '' if solved else 'unsolved').replace('{{STATUS_LINE}}', E(status_line))
page = page.replace('{{BODY}}', '\n'.join(body))
# Everything that gives away the key goes into DATA.secret (base64 JSON); page.js decodes it only when the solution spoiler is opened
# (and, without showing anything, for the self-test).
secret = {'key': SOL['key'] if solved else None, 'hist': HIST}
data = {'viz': {'ct': CT, 'known': 100} if solved else None,
        'tool': {'key': '0R1N2N3N4R5N6N7R8N9N01234ABCDEFGHIJ01234', 'text': 'AAAAAAAAAAAAAAAAAAAA', 'ct': CT},
        'secret': b64(json.dumps(secret)), 'check': {'known': KPT}}
page = page.replace('{{SIGABA_JS}}', rd('sigaba.js'))
page = page.replace('{{PAGE_JS}}', 'const DATA = ' + json.dumps(data) + ';\n' + rd('page.js'))
open(os.path.join(ROOT, 'index.html'), 'w').write(page)
print('wrote index.html', len(page))
