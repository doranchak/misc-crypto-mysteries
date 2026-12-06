"""Build chaos-strikes-back-scroll/index.html from the out_*.json results of the work scripts."""
import json, math, html, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CT, CT_WORDS, A

W = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(W)
def J(name):
    p = os.path.join(W, name)
    return json.load(open(p)) if os.path.exists(p) else None
esc = html.escape

prof = J('out_profile.json'); csp = J('out_monosub_csp.json'); cspn = J('out_csp_null.json')
sa = J('out_sa_monosub.json'); sah = J('out_sa_homophonic.json')
kf = J('out_keyfamilies.json'); tr = J('out_transpo.json'); wt = J('out_wordtests.json')
lang = J('out_langprofile.json'); anag = J('out_anagrams.json'); ext = J('out_extras.json')
texts = J('csb_texts.json'); jsm = J('jsmodel.json')

# ---------------------------------------------------------------- unicity numbers
cnt = collections.Counter(CT)
lg2fact = lambda n: math.lgamma(n + 1) / math.log(2)
bits_transp = lg2fact(56) - sum(lg2fact(v) for v in cnt.values())
D = 3.2
unicity = [
    ('Simple substitution (any 26-letter key)', math.log2(math.factorial(26)), 'tested exhaustively (dictionary CSP) + SA solver'),
    ('Homophonic, 20 cipher letters &rarr; any plaintext letters', 20 * math.log2(26), 'decidable on paper; in practice the SA solver overfits at 56 letters (section 2)'),
    ('Vigen&egrave;re, period 5 / 10', (5 * math.log2(26), 10 * math.log2(26)), 'dictionary &amp; game keys; surface statistics exclude random keys'),
    ('Any rearrangement of the 56 letters (anagram)', bits_transp, 'not decidable: every anagram is equally &ldquo;valid&rdquo;'),
    ('Codebook / invented word list / nomenclator', None, 'not decidable without the book'),
]

# ---------------------------------------------------------------- SVG helpers
def svg_open(w, h, label):
    return f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="{esc(label)}">'

def legend(items):
    out = '<div class="legend">'
    for name, cls, shape in items:
        sym = {'circle': '<circle cx="7" cy="7" r="5"/>', 'diamond': '<path d="M7 1 L13 7 L7 13 L1 7Z"/>',
               'square': '<rect x="2" y="2" width="10" height="10" rx="2"/>', 'tick': '<rect x="1" y="6" width="12" height="2.5"/>',
               'bar': '<rect x="2" y="2" width="10" height="10" rx="2"/>', 'line': '<rect x="1" y="6" width="12" height="2"/>'}[shape]
        out += f'<span><svg width="14" height="14" class="{cls}">{sym}</svg>{esc(name)}</span>'
    return out + '</div>'

def mark(shape, cls, x, y, tip, r=5):
    t = f' data-tip="{esc(tip)}"'
    if shape == 'circle': m = f'<circle class="{cls}" cx="{x:.1f}" cy="{y:.1f}" r="{r}"/>'
    elif shape == 'diamond': m = f'<path class="{cls}" d="M{x:.1f} {y - r - 1:.1f} L{x + r + 1:.1f} {y:.1f} L{x:.1f} {y + r + 1:.1f} L{x - r - 1:.1f} {y:.1f}Z"/>'
    else: m = f'<rect class="{cls}" x="{x - r:.1f}" y="{y - r:.1f}" width="{2 * r}" height="{2 * r}" rx="2"/>'
    return m + f'<circle class="hit" cx="{x:.1f}" cy="{y:.1f}" r="11"{t}/>'

def dotplot(rows, series, xmin, xmax, ticks, xlabel, title, labw=300, w=900, fmt='{:.2f}'):
    """rows: list of (label, {series_key: value}); series: list of (key, name, cls, shape)."""
    rh = 26; top = 14; h = top + rh * len(rows) + 40
    X = lambda v: labw + (v - xmin) / (xmax - xmin) * (w - labw - 20)
    s = svg_open(w, h, title)
    for t in ticks:
        s += f'<line class="grid" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{top - 6}" y2="{top + rh * len(rows)}"/>'
        s += f'<text x="{X(t):.1f}" y="{top + rh * len(rows) + 16}" text-anchor="middle">{fmt.format(t)}</text>'
    s += f'<text x="{(labw + w) / 2:.0f}" y="{h - 6}" text-anchor="middle">{esc(xlabel)}</text>'
    for i, (lab, vals) in enumerate(rows):
        y = top + rh * i + rh / 2
        s += f'<text class="rowlab" x="{labw - 10}" y="{y + 4:.1f}" text-anchor="end">{esc(lab)}</text>'
        xs = [X(v) for k, v in vals.items() if v is not None]
        if xs: s += f'<line class="connector" x1="{min(xs):.1f}" x2="{max(xs):.1f}" y1="{y:.1f}" y2="{y:.1f}"/>'
        for key, name, cls, shape in series:
            v = vals.get(key)
            if v is None: continue
            s += mark(shape, cls, X(max(xmin, min(xmax, v))), y, f'{lab}: {name} = {fmt.format(v)}')
    return f'<div class="chart"><p class="ttl">{esc(title)}</p>' + legend([(n, c, sh) for k, n, c, sh in series]) + s + '</svg></div>'

def profile_chart():
    mets = [('vowel', 'Vowel share (A E I O U)', 0.0, 0.6, [0, .1, .2, .3, .4, .5, .6], '{:.1f}'),
            ('maxrun', 'Longest consonant run in a word', 0, 12, [0, 2, 4, 6, 8, 10, 12], '{:.0f}'),
            ('uni', 'Letter-frequency fit to English (mean log p)', -4.4, -2.6, [-4.4, -4.0, -3.6, -3.2, -2.8], '{:.1f}'),
            ('lm', 'English 5-gram score per character', -3.8, -1.2, [-3.8, -3.4, -3.0, -2.6, -2.2, -1.8, -1.4], '{:.1f}')]
    out = '<div class="smallmult">'
    classes = list(prof['classes'])
    for key, title, lo, hi, ticks, fmt in mets:
        w, labw, rh, top = 470, 205, 24, 10; h = top + rh * len(classes) + 36
        X = lambda v: labw + (v - lo) / (hi - lo) * (w - labw - 14)
        s = svg_open(w, h, title)
        for t in ticks:
            s += f'<line class="grid" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{top - 4}" y2="{top + rh * len(classes)}"/>'
            s += f'<text x="{X(t):.1f}" y="{top + rh * len(classes) + 14}" text-anchor="middle">{fmt.format(t)}</text>'
        sv = prof['scroll'][key]
        s += f'<line class="scrollline" x1="{X(sv):.1f}" x2="{X(sv):.1f}" y1="{top - 4}" y2="{top + rh * len(classes)}"/>'
        s += f'<text class="scrolllab" x="{X(sv) + 4:.1f}" y="{top + rh * len(classes) + 28}">scroll {fmt.format(sv) if key == "maxrun" else round(sv, 2)}</text>'
        for i, c in enumerate(classes):
            r = prof['classes'][c][key]; y = top + rh * i + rh / 2
            short = c.replace(' of English', '').replace('English-like gibberish (Markov)', 'English-like gibberish').replace('Vowel/consonant-preserving substitution', 'V/C-preserving subst.')
            s += f'<text class="rowlab" x="{labw - 8}" y="{y + 4:.1f}" text-anchor="end">{esc(short)}</text>'
            s += f'<line class="range" x1="{X(r["p05"]):.1f}" x2="{X(r["p95"]):.1f}" y1="{y:.1f}" y2="{y:.1f}"/>'
            tip = f'{c}: mean {r["mean"]:.2f}, 90% range {r["p05"]:.2f} to {r["p95"]:.2f}; scroll {sv:.2f}'
            s += mark('circle', 's1', X(r['mean']), y, tip, 4.5)
        out += f'<div class="chart"><p class="ttl">{esc(title)}</p>{s}</svg></div>'
    return out + '</div>'

def letter_chart():
    import re
    corpus_freq = {'E': 12.7, 'T': 9.1, 'A': 8.2, 'O': 7.5, 'I': 7.0, 'N': 6.7, 'S': 6.3, 'H': 6.1, 'R': 6.0, 'D': 4.3, 'L': 4.0,
                   'C': 2.8, 'U': 2.8, 'M': 2.4, 'W': 2.4, 'F': 2.2, 'G': 2.0, 'Y': 2.0, 'P': 1.9, 'B': 1.5, 'V': 1.0, 'K': 0.8,
                   'J': 0.15, 'X': 0.15, 'Q': 0.1, 'Z': 0.07}
    w, h, l, b, t = 900, 230, 40, 30, 12
    bw = (w - l - 10) / 26; Y = lambda v: h - b - v / 9 * (h - b - t)
    s = svg_open(w, h, 'Letter counts in the scroll vs English expectation')
    for v in range(0, 10, 2):
        s += f'<line class="grid" x1="{l}" x2="{w - 10}" y1="{Y(v):.1f}" y2="{Y(v):.1f}"/><text x="{l - 6}" y="{Y(v) + 4:.1f}" text-anchor="end">{v}</text>'
    for i, ch in enumerate(A):
        x = l + i * bw + 3; c = cnt.get(ch, 0); e = corpus_freq[ch] / 100 * 56
        if c:
            s += f'<path class="bar" d="M{x:.1f} {Y(0):.1f} V{Y(c) + 4:.1f} Q{x:.1f} {Y(c):.1f} {x + 4:.1f} {Y(c):.1f} H{x + bw - 10:.1f} Q{x + bw - 6:.1f} {Y(c):.1f} {x + bw - 6:.1f} {Y(c) + 4:.1f} V{Y(0):.1f}Z"/>'
        s += f'<rect class="exp" x="{x - 1:.1f}" y="{Y(e) - 1.25:.1f}" width="{bw - 4:.1f}" height="2.5" rx="1"/>'
        s += f'<rect class="hit" x="{x - 2:.1f}" y="{t}" width="{bw:.1f}" height="{h - b - t}" data-tip="{ch}: {c} in the scroll, {e:.1f} expected in 56 English letters"/>'
        s += f'<text x="{x + bw / 2 - 3:.1f}" y="{h - b + 16}" text-anchor="middle" class="{"absent" if not c else ""}">{ch}</text>'
    s += f'<line class="base" x1="{l}" x2="{w - 10}" y1="{Y(0):.1f}" y2="{Y(0):.1f}"/>'
    return ('<div class="chart"><p class="ttl">Letter counts in the scroll vs. what 56 letters of English would give</p>'
            + legend([('count in the scroll', 's1', 'bar'), ('English expectation', 'expk', 'tick')]) + s + '</svg></div>')

def lang_chart():
    NAMES = {'english (reddit)': 'English (reddit)', 'english': 'English (wortschatz)'}
    rows = sorted(((NAMES.get(k, k.capitalize()), v) for k, v in lang.items()), key=lambda kv: -kv[1]['scroll']['z'])
    w, labw, rh, top = 900, 170, 24, 10; h = top + rh * len(rows) + 36
    lo, hi = 0, 12; X = lambda v: labw + (v - lo) / (hi - lo) * (w - labw - 20)
    s = svg_open(w, h, 'Language affinity z-scores')
    for t in range(0, 13, 2):
        s += f'<line class="grid" x1="{X(t):.1f}" x2="{X(t):.1f}" y1="{top - 4}" y2="{top + rh * len(rows)}"/><text x="{X(t):.1f}" y="{top + rh * len(rows) + 14}" text-anchor="middle">{t}</text>'
    s += f'<text x="{(labw + w) / 2:.0f}" y="{h - 4}" text-anchor="middle">local-structure z-score vs. shuffles of the same letters</text>'
    for i, (name, r) in enumerate(rows):
        y = top + rh * i + rh / 2; z = r['scroll']['z']; ze = r['real English']['z']
        s += f'<text class="rowlab" x="{labw - 8}" y="{y + 4:.1f}" text-anchor="end">{esc(name)}</text>'
        s += f'<path class="bar" d="M{X(0):.1f} {y - 7:.1f} H{X(z) - 4:.1f} Q{X(z):.1f} {y - 7:.1f} {X(z):.1f} {y - 3:.1f} V{y + 3:.1f} Q{X(z):.1f} {y + 7:.1f} {X(z) - 4:.1f} {y + 7:.1f} H{X(0):.1f}Z"/>'
        s += f'<rect class="exp" x="{X(ze) - 1.25:.1f}" y="{y - 9:.1f}" width="2.5" height="18" rx="1"/>'
        s += f'<rect class="hit" x="{labw}" y="{y - 11:.1f}" width="{w - labw}" height="22" data-tip="{name} model: scroll z = {z:+.1f}; a real English sentence z = {ze:+.1f}"/>'
    return ('<div class="chart"><p class="ttl">How much of each language&rsquo;s local letter structure the scroll shows</p>'
            + legend([('scroll', 's1', 'bar'), ('a real English sentence, same model', 'expk', 'tick')]) + s + '</svg></div>')

# ---------------------------------------------------------------- key-family + transposition charts
def family_charts():
    rows = []
    F = kf['families']
    for fam, v in F.items():
        rows.append((fam, {'ctrl': v['ctrl_score_mean'], 'null': max(v['gib_max'], v['shuf_max']), 'scroll': v['best']}))
    if sa:
        rows.insert(0, ('Simple substitution, SA solver', {'ctrl': sum(c['score'] for c in sa['controls']) / len(sa['controls']),
                                                          'null': max(max(sa['null_gib']), max(sa['null_shuf'])), 'scroll': sa['scroll']['score']}))
    if sah:
        rows.insert(1, ('Homophonic substitution, SA solver', {'ctrl': sum(c['score'] for c in sah['controls']) / len(sah['controls']),
                                                              'null': max(max(sah['null_gib']), max(sah['null_shuf'])), 'scroll': sah['scroll']['score']}))
    ser = [('ctrl', 'planted English controls (mean of best)', 's1', 'circle'),
           ('null', 'texts with no message (max of best)', 's3', 'square'),
           ('scroll', 'the scroll (best)', 's2', 'diamond')]
    a = dotplot(rows, ser, -3.6, -1.2, [-3.6, -3.2, -2.8, -2.4, -2.0, -1.6, -1.2],
                'English 5-gram log-probability per character (higher = more like English)',
                'Keyed letter ciphers: best decryption found, word breaks kept', labw=320)
    rows2 = [(f, {'ctrl': v['ctrl_mean'], 'null': v['null_max'], 'scroll': v['best']}) for f, v in tr['families'].items()]
    rows2.append(('Scroll read straight (no rearrangement)', {'scroll': tr['identity_score']}))
    b = dotplot(rows2, ser, 40, 160, [40, 60, 80, 100, 120, 140, 160],
                'mean AZdecrypt 5-gram score (higher = more like English)',
                'Transpositions of the 56 letters: best reading found', labw=380, fmt='{:.0f}')
    return a, b

# ---------------------------------------------------------------- tables
def fam_table():
    out = '<table class="fam"><tr><th>Family</th><th class="num">keys tried</th><th class="num">scroll best</th><th class="num">dict. words</th><th class="num">no-message max</th><th class="num">controls solved</th><th class="num">control score</th></tr>'
    nkeys = {'Caesar / affine / Atbash': '312', 'Reversals (+ Caesar)': '52', 'Vowel-ring / consonant-ring shifts': '223',
             'Keyboard layout swaps / shifts': '24', 'Vigenere/Beaufort, dictionary + game keys': '175k',
             'Same, key restarting each word': '175k', 'Running key (Gor coin, game texts)': '1,743',
             'Autokey, dictionary + game primers': '40k'}
    if sa:
        c = sa['controls']
        out += (f'<tr><td>Simple substitution, SA (AZdecrypt-style, 30&times;30k steps)</td><td class="num">26!</td><td class="num">{sa["scroll"]["score"]:.2f}</td>'
                f'<td class="num">{sa["scroll"]["cover"]:.0%}</td><td class="num">{max(max(sa["null_gib"]), max(sa["null_shuf"])):.2f}</td>'
                f'<td class="num">{sum(x["acc"] >= .9 for x in c)}/{len(c)}</td><td class="num">{sum(x["score"] for x in c) / len(c):.2f}</td></tr>')
    if sah:
        c = sah['controls']
        out += (f'<tr><td>Homophonic substitution, SA</td><td class="num">26<sup>20</sup></td><td class="num">{sah["scroll"]["score"]:.2f}</td>'
                f'<td class="num">{sah["scroll"]["cover"]:.0%}</td><td class="num">{max(max(sah["null_gib"]), max(sah["null_shuf"])):.2f}</td>'
                f'<td class="num">{sum(x["acc"] >= .9 for x in c)}/{len(c)}</td><td class="num">{sum(x["score"] for x in c) / len(c):.2f}</td></tr>')
    for f, v in kf['families'].items():
        out += (f'<tr><td>{esc(f.replace("Vigenere", "Vigenère"))}</td><td class="num">{nkeys.get(f, "")}</td><td class="num">{v["best"]:.2f}</td>'
                f'<td class="num">{v["cover"]:.0%}</td><td class="num">{max(v["gib_max"], v["shuf_max"]):.2f}</td>'
                f'<td class="num">{v["ctrl_solved"]}/{v["ctrl_n"]}</td><td class="num">{v["ctrl_score_mean"]:.2f}</td></tr>')
    return out + '</table>'

def tr_table():
    out = '<table class="fam"><tr><th>Family</th><th class="num">orders tried</th><th class="num">scroll best</th><th class="num">shuffled-letter null max</th><th class="num">controls solved</th><th class="num">control score</th></tr>'
    for f, v in tr['families'].items():
        out += (f'<tr><td>{esc(f)}</td><td class="num">{v["n"]:,}</td><td class="num">{v["best"]:.0f}</td><td class="num">{v["null_max"]:.0f}</td>'
                f'<td class="num">{v["ctrl_solved"]}/20</td><td class="num">{v["ctrl_mean"]:.0f}</td></tr>')
    return out + '</table>'

def storage_table():
    t = next(x for x in texts if x['offset'] == 15062)
    def ch(c):
        return chr(65 + c) if c < 26 else {26: '␣', 27: '.', 28: '⏎', 29: '{29}', 30: 'esc', 31: 'END'}[c]
    cells = ''
    done = False
    for wd in t['words']:
        w = int(wd, 16); cs = [(w >> 10) & 31, (w >> 5) & 31, w & 31]
        trip = ''
        for c in cs:
            k = 'brk' if c == 28 else ('end' if c == 31 else ('pad' if done else ''))
            trip += f'<span class="c {k}" title="code {c}">{ch(c) if not done else "·"}</span>'
            if c == 31: done = True
        cells += f'<div class="w"><div class="hex">{wd}</div><div class="trip">{trip}</div></div>'
    return f'<div class="store">{cells}</div>'

def context_table():
    rows = ''
    for t in texts:
        if t['offset'] == 15226: txt = '(ASCII map of the surrounding corridors)'
        elif t['offset'] == 14960: txt = 'HALK / GONZO BARBARIAN (champion mirror text with stats coded as letters)'
        else: txt = t['text'].replace('/', ' / ')
        hl = ' class="hl"' if t['offset'] == 15062 else ''
        if abs(t['offset'] - 15062) <= 120 or t['offset'] == 15062:
            rows += f'<tr{hl}><td class="num">{t["offset"]}</td><td class="mono">{esc(txt)}</td></tr>'
    return f'<table class="ctx"><tr><th class="num">byte offset</th><th>text</th></tr>{rows}</table>'

# ---------------------------------------------------------------- forum digest
DIGEST = [
 ('2002', 'ChristopheF', 'Launches the &ldquo;Quest for the Holy Scroll&rdquo;; proposes an anagram that keeps word lengths and order.', 'Untestable: 898 exact anagram word-sets found in 90 s (below).'),
 ('2002', 'Paul Stevens', 'Hand-made, not software: two Q&rsquo;s each followed by U; no H; too many N.', 'Confirmed: the Q-U pairs, max-2 consonant runs and 41% vowels rule out machine ciphers of English.'),
 ('2002&ndash;03', 'beowuuf', 'Text falls into six-letter blocks (GRYNIX JERNUM QUEYKI &hellip;) &rarr; a block transposition with ANA as a null.', 'The six-letter blocks depended on the bogus J (GRYNIX|ERNUMQ|&hellip;); columnar/route orders tested, none read.'),
 ('2003', 'PicturesInTheDark, ChristopheF', 'AQUANTANA pattern (A at 1,4,7,9; N at 5,8) has no English match &rarr; not a simple substitution of English.', 'Confirmed exhaustively with 60k-word and 236k-word dictionaries plus a game lexicon.'),
 ('2003', 'Steve Hall, beowuuf', 'Fighting Fantasy style vowel/consonant shifting.', 'All 223 vowel-ring &times; consonant-ring shifts tested: nothing.'),
 ('2003', 'Zyx', 'The &ldquo;J&rdquo; in &ldquo;jernum&rdquo; comes from a bug in early CSBwin.', 'Confirmed from the raw dungeon bytes (two line-break codes, no J).'),
 ('2003&ndash;10', 'Flora, Zyx, PaulH, Gandalf', 'Joke &ldquo;solutions&rdquo; (Geek&hellip;, onyx keys, Gor language).', 'Gandalf&rsquo;s ox-plough reading tested: nothing.'),
 ('2004', 'Toni Y', 'Uppercase ASCII sum of AQUANTANA = 666.', 'True, but 1.5% of 12-word gibberish texts contain such a word before counting other &ldquo;special&rdquo; numbers.'),
 ('2003&ndash;07', 'ChristopheF, Gambit37', 'Bob Retelle (FTL consultant, hint-book author): &ldquo;Another red herring&hellip; left over from something that was going to be included in the game, but was left out at the last minute&hellip; the scroll can&rsquo;t be decoded.&rdquo;', 'Consistent with every result here.'),
 ('2006', 'Sophia', 'Found in a chest with a magnifier and Gor coins, so it might tie to the boxed Gor coin (&ldquo;Danger thus reveals its face&rdquo;).', 'Gor-coin running keys and keywords tested: nothing.'),
 ('2009', 'Jan', 'Letter-frequency order reads &ldquo;N E A R U I O Y S&rdquo; (&ldquo;near you is&rdquo;).', 'Ties (R/U; I/O/Y; D/K/M/Q/S/W) can be put in any order, so the reading is chosen, not found.'),
 ('2010', 'Gandalf', 'Exact anagram: &ldquo;Wanderer many squeaks grant an unique corbum, I do a new fine onyx key&rdquo;.', 'Verified exact, and one of countless.'),
 ('2010', 'Rasmus, Sphenx', 'Run it through a spell-checker (FTL&rsquo;s parent company made spell-checkers).', 'No mechanism; nearest real words are not closer than for gibberish.'),
 ('2020', 'Sphenx', 'Picture spelling FTL staff names (WAYNE NANCY DOUG DENNIS MIKE NEWTON ANDY JAROS BRUCE) from the scroll&rsquo;s letters.', 'JAROS needs the bug-only J; letters reused freely; 41% of common first names can be spelled the same way.'),
 ('2020', 'andyvvc (thread 31384)', 'Suggests trying AZdecrypt (links the Z340 solution video).', 'Done here: substitution and homophonic SA solvers find nothing above null.'),
]

def digest_table():
    rows = ''.join(f'<tr><td>{y}</td><td>{who}</td><td>{idea}</td><td>{res}</td></tr>' for y, who, idea, res in DIGEST)
    return f'<table class="dig"><tr><th>Year</th><th>Who</th><th>Idea / claim</th><th>Status after this analysis</th></tr>{rows}</table>'

# ---------------------------------------------------------------- numbers for the text
pr = prof['classes']
def pct_le(cls, k): return pr[cls][k]['frac_le']
def fmtp(x): return 'none' if x == 0 else (f'{x:.1%}')
csp_top = csp['top60k']['runs'] if csp else []
csp_web = csp['web2']['runs'] if csp else []
k2_sets = sum(1 for r in csp_top if r['K'] == 2)
csp_all_zero = all(r['n'] == 0 for r in csp_top + csp_web)
csp_any_timeout = any(r['timeout'] for r in csp_top + csp_web)
null_zero = all(r['K1'] == 0 and r['K2_sets_with_solutions'] == 0 for r in cspn) if cspn else None
ana_examples = [
 'BOXING DRY EASE EQUATION FAN MENU MONKEY QUAD RICKY SAN UN WARREN WE',
 'A ACQUIRED ANY ARMY BANKING DOWN EN EU FERRY MIX NU ON QUOTE WEAKNESS',
 'ANNEX AQUA BOUQUET COOKING DAWN ES FUNNY MARKED RE SIM WIRE YARN YEN',
 'ANNA ASSAY BREAKDOWN CUE EN FOG INQUIRY MERRY NO QUANTUM WEEKEND XI',
]
ana_examples = [a for a in ana_examples if a in set(anag or [])] or (anag or [])[:3]
sw = wt['scroll_words']

def u_rows():
    out = ''
    for name, bits, note in unicity:
        if bits is None: b, u = '&infin;', '&infin;'
        elif isinstance(bits, tuple): b = f'{bits[0]:.0f} / {bits[1]:.0f}'; u = f'{bits[0] / D:.0f} / {bits[1] / D:.0f}'
        else: b = f'{bits:.0f}'; u = f'{bits / D:.0f}'
        dec = 'yes' if (bits is not None and (max(bits) if isinstance(bits, tuple) else bits) / D < 56) else '<b>no</b>'
        out += f'<tr><td>{name}</td><td class="num">{b}</td><td class="num">{u}</td><td>{dec}</td><td>{note}</td></tr>'
    return out

chart_kf, chart_tr = family_charts()
storage = storage_table()

page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Chaos Strikes Back &ldquo;Grynix&rdquo; scroll (1989): unsolved, and most likely not a cipher</title>
<style>
  :root {{
    --bg:#fafaf8; --fg:#1d1d1b; --muted:#666662; --line:#dcdcd4; --card:#fff;
    --accent:#0b6e4f; --warn:#a4400f; --warn-bg:#fbeadf; --ok-bg:#e3f3ec;
    --grid:#e8e8e2; --s1:#257de0; --s2:#f47230; --s3:#00b894; --exp:#191919;
    --mono: Menlo,Consolas,"DejaVu Sans Mono",ui-monospace,monospace;
  }}
  @media (prefers-color-scheme: dark) {{
    :root {{ --bg:#17181a; --fg:#e8e8e3; --muted:#9c9c94; --line:#333537; --card:#1f2022;
      --accent:#5fd1a2; --warn:#f0a070; --warn-bg:#3a2416; --ok-bg:#173326;
      --grid:#2a2c2e; --s1:#338ced; --s2:#e76624; --s3:#00a888; --exp:#efefef; }}
  }}
  *{{box-sizing:border-box}}
  body{{margin:0;background:var(--bg);color:var(--fg);font:16px/1.55 system-ui,-apple-system,"Segoe UI",sans-serif}}
  main{{max-width:1000px;margin:0 auto;padding:32px 20px 80px}}
  h1{{font-size:1.6rem;margin:0 0 4px;line-height:1.25}}
  h2{{font-size:1.2rem;margin:44px 0 8px;padding-top:10px;border-top:1px solid var(--line)}}
  h3{{font-size:1rem;margin:22px 0 6px}}
  p{{margin:8px 0}} .sub{{color:var(--muted);margin-bottom:18px}}
  code,.mono{{font-family:var(--mono);font-size:.9em}}
  a{{color:var(--accent)}}
  .card{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:16px 18px;margin:12px 0}}
  .status{{background:var(--warn-bg);border-color:var(--warn)}}
  .status .big{{font-size:1.2rem;font-weight:650;line-height:1.4}}
  .label{{font-size:.75rem;letter-spacing:.06em;text-transform:uppercase;color:var(--muted);margin-bottom:4px}}
  table{{border-collapse:collapse;font-size:.88rem;width:100%}}
  th,td{{border-bottom:1px solid var(--line);padding:4px 8px;text-align:left;vertical-align:top}}
  th{{color:var(--muted);font-weight:600}}
  td.num,th.num{{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}}
  tr.hl td{{background:var(--warn-bg);font-weight:600}}
  ul,ol{{margin:6px 0 6px 22px;padding:0}} li{{margin:4px 0}}
  .two{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:18px 28px;align-items:start}}
  @media (max-width:760px){{.two{{grid-template-columns:1fr}}}}
  .small{{font-size:.86rem;color:var(--muted)}}
  details{{margin:8px 0}} summary{{cursor:pointer;color:var(--muted);font-size:.9rem}}
  img.shot{{width:100%;image-rendering:pixelated;border-radius:8px;border:1px solid var(--line);display:block}}
  pre.scroll{{font-family:var(--mono);font-size:1.35rem;line-height:1.5;text-align:center;margin:0;letter-spacing:.08em}}
  .chart{{margin:14px 0}} .chart svg{{display:block;width:100%;height:auto}}
  .chart text{{font-family:var(--mono);font-size:11px;fill:var(--muted)}}
  .chart text.rowlab{{fill:var(--fg)}} .chart text.absent{{opacity:.45}}
  .chart .ttl{{font:600 .95rem system-ui,sans-serif;margin:0 0 4px}}
  .chart .grid{{stroke:var(--grid);stroke-width:1}} .chart .base{{stroke:var(--muted);stroke-width:1}}
  .chart .connector{{stroke:var(--line);stroke-width:2}}
  .chart .range{{stroke:var(--s1);stroke-width:2;stroke-linecap:round;opacity:.45}}
  .chart .s1{{fill:var(--s1);stroke:var(--card);stroke-width:2}} .chart .s2{{fill:var(--s2);stroke:var(--card);stroke-width:2}}
  .chart .s3{{fill:var(--s3);stroke:var(--card);stroke-width:2}}
  .chart .bar{{fill:var(--s1)}} .chart .exp{{fill:var(--exp)}}
  .chart .scrollline{{stroke:var(--s2);stroke-width:2}} .chart text.scrolllab{{fill:var(--fg)}}
  .chart .hit{{fill:transparent}}
  .legend{{display:flex;flex-wrap:wrap;gap:4px 16px;font-size:.82rem;color:var(--muted);margin:2px 0 6px}}
  .legend span{{display:inline-flex;align-items:center;gap:6px}}
  .chart .legend svg{{display:inline-block;width:14px;height:14px;flex:none}}
  .legend .s1{{fill:var(--s1)}} .legend .s2{{fill:var(--s2)}} .legend .s3{{fill:var(--s3)}} .legend .expk{{fill:var(--exp)}}
  .smallmult{{display:grid;grid-template-columns:1fr 1fr;gap:4px 22px}}
  @media (max-width:760px){{.smallmult{{grid-template-columns:1fr}}}}
  #tip{{position:fixed;pointer-events:none;background:var(--fg);color:var(--bg);font-size:.8rem;padding:4px 8px;border-radius:5px;display:none;z-index:9;max-width:420px}}
  .store{{display:flex;flex-wrap:wrap;gap:4px}}
  .store .w{{border:1px solid var(--line);border-radius:6px;padding:2px 4px;text-align:center;background:var(--card)}}
  .store .hex{{font-family:var(--mono);font-size:.68rem;color:var(--muted)}}
  .store .c{{display:inline-block;width:1.25em;font-family:var(--mono);font-weight:600}}
  .store .c.brk{{color:var(--s2)}} .store .c.end{{color:var(--s3);font-size:.7em}} .store .c.pad{{color:var(--muted)}}
  table.ctx td{{padding:2px 8px}}
  table.dig td:first-child{{white-space:nowrap}} table.dig td:nth-child(2){{white-space:nowrap}}
  .wb label{{font-size:.85rem;color:var(--muted);margin-right:6px}}
  .wb input,.wb select,.wb textarea,.wb button{{font:inherit;font-size:.9rem;background:var(--card);color:var(--fg);border:1px solid var(--line);border-radius:6px;padding:4px 6px}}
  .wb textarea{{width:100%;font-family:var(--mono)}}
  .wb button{{cursor:pointer}} .wb button:hover{{border-color:var(--accent)}}
  .wb .row{{display:flex;flex-wrap:wrap;gap:8px 14px;align-items:center;margin:8px 0}}
  .wb .out{{font-family:var(--mono);font-size:1.15rem;letter-spacing:.05em;word-break:break-word;padding:8px 10px;border:1px dashed var(--line);border-radius:6px;min-height:2.4em}}
  .wb .out .dw{{background:var(--ok-bg);border-radius:3px;outline:1px solid var(--accent)}}
  .meter{{position:relative;height:30px;margin:10px 0 22px;border-radius:4px;background:linear-gradient(90deg,var(--grid),var(--grid))}}
  .meter .fill{{position:absolute;left:0;top:9px;height:12px;border-radius:0 4px 4px 0;background:var(--s1)}}
  .meter .ref{{position:absolute;top:0;width:2px;height:30px;background:var(--fg)}}
  .meter .ref span{{position:absolute;top:31px;transform:translateX(-50%);font-size:.7rem;color:var(--muted);white-space:nowrap}}
  .bf{{font-family:var(--mono);font-size:.85rem}}
  .pool{{display:flex;flex-wrap:wrap;gap:3px;margin:6px 0}}
  .pool span{{font-family:var(--mono);font-size:.85rem;border:1px solid var(--line);border-radius:4px;padding:0 5px}}
  .pool span.miss{{border-color:var(--warn);color:var(--warn)}} .pool span.done{{opacity:.35}}
  .ok{{color:var(--accent);font-weight:600}} .bad{{color:var(--warn);font-weight:600}}
</style>
</head>
<body>
<div id="tip"></div>
<main>
<h1>Chaos Strikes Back &ldquo;Grynix&rdquo; scroll (1989): unsolved, and most likely not a cipher</h1>
<p class="sub">The mystery scroll from the Atari ST version of FTL&rsquo;s <i>Chaos Strikes Back</i> (level 8, chest at (08,06,35)). Sources: the Dungeon Master Forum topic <a href="https://www.dungeon-master.com/forum/viewtopic.php?t=22748">&ldquo;Quest for the Holy Scroll&rdquo;</a> (355 posts, 2002&ndash;2021) and the <a href="https://www.dungeon-master.com/forum/viewtopic.php?t=31384">AZdecrypt follow-up</a> (2020&ndash;21). Analysis: 2026-12-05.</p>

<div class="card status">
  <div class="label">Status</div>
  <div class="big">Unsolved. Every cipher family that a 56-letter text can actually decide was tested against controls and null texts, and none produces English. What the scroll does look like is hand-invented pseudo-language.</div>
  <p>That fits FTL consultant Bob Retelle&rsquo;s account: a red herring &ldquo;left over from something that was going to be included in the game, but was left out at the last minute&hellip; the scroll can&rsquo;t be decoded&rdquo;. The families that remain open (anagram, codebook, invented word list) cannot be decided from 56 letters, so only outside evidence (FTL design notes, or the author) could settle them.</p>
</div>

<h2>The scroll</h2>
<div class="two">
  <div>
    <img class="shot" src="img/scroll.png" alt="In-game screenshot of the scroll: GRYNIX / ERNUM QUEY KI / SKEBOW REDNIM / U OS DEY / WEFNA ENOCARN / AQUANTANA">
    <p class="small">Atari ST screenshot (dmweb.free.fr). The Amiga version replaced it with a magic-map scroll reading &ldquo;Oh Gor Ku&rdquo;.</p>
  </div>
  <div>
    <div class="card"><pre class="scroll">GRYNIX

ERNUM QUEY KI
SKEBOW REDNIM
U OS DEY
WEFNA ENOCARN
AQUANTANA</pre></div>
    <p><b>56 letters, 12 words.</b> No H, J, L, P, V or Z. N&times;8, E&times;7, A&times;6, R&times;4, U&times;4, I/O/Y&times;3, D/K/M/Q/S/W&times;2, B/C/F/G/T/X&times;1. GRYNIX stands alone on the first line, followed by a blank line, like a title.</p>
    <p><b>&ldquo;jernum&rdquo; is wrong.</b> The first forum post (and several anagrams built from it) used <i>JERNUM</i>. That J was produced by a decoding bug in early CSBwin, which Zyx noticed in 2003. The text you quoted (<i>ernum</i>) is the correct one.</p>
  </div>
</div>

<h3>What is actually stored in the dungeon</h3>
<p>I pulled the CSB starting game (<code>csbgame2.dat</code>, identical to <code>mini.dat</code>, from Paul Stevens&rsquo; CSBwin distribution) and decoded its text table. Like every DM/CSB text, the scroll is stored as 16-bit words, each holding three 5-bit codes (0&ndash;25 = A&ndash;Z, 26 = space, 28 = line break, 30 = escape, 31 = end). The scroll begins at byte 15062:</p>
{storage}
<p class="small"><span style="color:var(--s2);font-weight:600">&#9166;</span> = line-break code 28; <span style="color:var(--s3);font-weight:600">END</span> = code 31; &middot; = padding. The data holds exactly the visible text: two line breaks after GRYNIX, one after each line, and nothing else. There are no escape codes, hidden letters or trailing data, so the CSBwin &ldquo;J&rdquo; came from mishandling the double line break.</p>
<details><summary>Neighbouring strings in the text table (the scroll sits among ordinary wall and scroll texts)</summary>
{context_table()}
<p class="small">The whole table (45 strings, offsets 14894&ndash;15560) is in <code>work/csb_texts.json</code>. The CSB Hint Oracle&rsquo;s ~200 hint titles (<code>hcsb.hct</code>) mention nothing about this scroll, the magnifier or the coins.</p>
</details>

<h2>Findings in brief</h2>
<ol>
  <li><b>It looks like English, but only on the surface.</b> 41% vowels, never more than two consonants in a row, and both Q&rsquo;s followed by U. Machine ciphers of English do not look like that. Of 1,500 samples each, {fmtp(pct_le("Simple substitution of English", "maxrun"))} of simple-substitution, {fmtp(pct_le("Vigenere (period 3-8) of English", "maxrun"))} of Vigen&egrave;re and {fmtp(pct_le("Anagram/transposition of English", "maxrun"))} of transposed English samples keep every consonant run this short.</li>
  <li><b>The letter mix is not English.</b> Too many N, Q, K, Y, W and X; no H or L; one T. Only {fmtp(pct_le("English prose", "uni"))} of real English samples fit English letter frequencies this badly, so a plain anagram of an ordinary English sentence is unlikely too.</li>
  <li><b>Simple substitution is impossible, not just unlikely.</b> No English word has AQUANTANA&rsquo;s letter pattern. Even with AQUANTANA <i>and any one other word</i> treated as names, an exhaustive search finds <b>{"no" if csp_all_zero else "some"}</b> key that turns the remaining words into dictionary words (60k list + 236k <code>web2</code> + a DM/CSB lexicon).{" No search timed out." if not csp_any_timeout else ""} Planted English controls solve in 0.1 s.</li>
  <li><b>Keyed ciphers, AZdecrypt-style solving and transpositions all fail.</b> 15 families were tested, each calibrated with planted English controls and with texts that carry no message. The scroll&rsquo;s best result is always far from English. In 13 families it does not even beat the best no-message text; the other two are transposition reads that just keep long stretches of the scroll in its original order.</li>
  <li><b>The words are not disguised real words.</b> The scroll has fewer dictionary words and near-misses than English-sounding gibberish, and its anagram or reversal hits (REDNIM&rarr;REMIND, OS&rarr;SO, DEY&rarr;DYE) occur at chance rate.</li>
  <li><b>The forum&rsquo;s &ldquo;signals&rdquo; are coincidences</b> (ASCII 666, FTL staff names, &ldquo;NEAR U&rdquo; in the frequency order) or rely on the bogus J.</li>
  <li><b>Most likely origin:</b> invented fantasy words with a Latin/Romance flavour (aqua-, -ana, qu-). The scroll&rsquo;s local letter structure leans Portuguese/Italian/Spanish rather than English, but it is far weaker than any real language. That fits a placeholder for a cut puzzle, as Retelle said.</li>
</ol>

<h2>1. What kind of text is it?</h2>
<p>Each panel compares the scroll (orange line) with 1,500 samples of six text types, all with 12 words: English prose; English-sounding gibberish (an order-3 letter Markov chain over English words); and English put through simple substitution, vowel/consonant-preserving substitution, Vigen&egrave;re (period 3&ndash;8) or a full letter shuffle. Dots are means and bars are 90% ranges. Hover for values.</p>
{profile_chart()}
<p>On vowel share and consonant runs the scroll sits with English, gibberish and the one cipher type that keeps vowels as vowels. On letter frequencies it is far from English. On the overall English 5-gram score it falls between gibberish and ciphertext. A vowel/consonant-preserving substitution would explain the shape but not the Q-U pairs: under such a key the letter that becomes Q would have to precede the letter that becomes U both times. It is also covered by the exhaustive substitution search in section 2.</p>
{letter_chart()}

<h2>2. Substitution: exhaustive and AZdecrypt-style</h2>
<p><b>Dictionary search.</b> Every word must become a dictionary word with the same letter pattern, under one consistent one-to-one key. AQUANTANA has no pattern match in any list, so it has to be a name. With it free, and with each of the other 11 words also tried as a second name ({k2_sets} combinations per dictionary), there are <b>zero solutions</b> with the 60k frequency list + game lexicon and zero with <code>/usr/share/dict/web2</code> (236k words). For calibration, the same search on 8 English-sounding gibberish texts {"also finds zero" if null_zero else "finds solutions"}, while 3/3 planted English sentences return their true plaintext in about 0.1 s. Simple substitution of English with word breaks is therefore excluded outright.</p>
<p><b>Simulated annealing</b> (an AZdecrypt-like hill-climber with a word-aware 5-gram model). It recovers {sum(x["acc"] >= .9 for x in sa["controls"])}/{len(sa["controls"])} planted English controls of the same size. On the scroll its best key scores {sa["scroll"]["score"]:.2f}/char with {sa["scroll"]["cover"]:.0%} dictionary words. That is the same as English-sounding gibberish ({sum(sa["null_gib"]) / len(sa["null_gib"]):.2f} on average) and no better than shuffles of the scroll&rsquo;s own letters (best {max(sa["null_shuf"]):.2f}), even though the scroll got 9&times; more search effort than each null.{(" <b>Homophonic</b> version (any cipher letter may map to any plaintext letter): at 56 letters this solver overfits. No-message texts average " + format(sum(sah["null_gib"]) / len(sah["null_gib"]), ".2f") + " and reach " + format(max(max(sah["null_gib"]), max(sah["null_shuf"])), ".2f") + ", above the planted controls (" + format(sum(c["score"] for c in sah["controls"]) / len(sah["controls"]), ".2f") + ", " + str(sum(x["acc"] >= .9 for x in sah["controls"])) + "/" + str(len(sah["controls"])) + " solved). The scroll scores " + format(sah["scroll"]["score"], ".2f") + ", exactly a typical no-message value, with " + format(sah["scroll"]["cover"], ".0%") + " dictionary words. So there is no signal, and this family is not practically decidable at this length either.") if sah else ""}</p>

<h2>3. Keyed letter ciphers</h2>
<p>Each family was run on the scroll, on 60 English-sounding gibberish texts and 60 shuffles of the scroll (texts with no message), and on 20 planted English controls enciphered with a random key from that family. Keys include every word of 2&ndash;12 letters in the 60k list plus a game vocabulary: spell runes, monsters, items, FTL staff, &ldquo;Gor&rdquo;, the coin motto and so on. Running keys come from the Gor coin motto and all 42 other texts in the CSB dungeon.</p>
{chart_kf}
{fam_table()}
<p class="small">Score = mean log-probability per character under an interpolated character 5-gram model with word breaks. Real English scores about &minus;1.4, the scroll as written &minus;3.12. The keyboard family solves only 6/20 controls outright because some layout swaps send letters to punctuation keys and lose them, but its control score (&minus;1.63) still shows the plaintext coming through.</p>

<h2>4. Transpositions (rearranging the 56 letters)</h2>
{chart_tr}
{tr_table()}
<p class="small">Some routes beat the shuffled-letter null only because they keep long stretches of the scroll in its original order, and the scroll is English-like in shape. Their absolute scores (&le;{max(v["best"] for v in tr["families"].values()):.0f}) are nowhere near real English (~140). Reading the columns of the centred on-screen layout scores {min(v["score"] for k, v in ext.items() if k != "rotations"):.0f}&ndash;{max(v["score"] for k, v in ext.items() if k != "rotations"):.0f}.</p>

<h2>5. Are the words disguised real words?</h2>
<table class="fam"><tr><th>Measure (12 words)</th><th class="num">scroll</th><th class="num">gibberish mean</th><th class="num">P(gibberish &ge; scroll)</th></tr>
<tr><td>words that are dictionary words</td><td class="num">{wt["scroll"]["words"]}</td><td class="num">{wt["null"]["words"]["mean"]:.1f}</td><td class="num">{wt["null"]["words"]["frac_ge"]:.2f}</td></tr>
<tr><td>words with a one-letter-edit dictionary neighbour</td><td class="num">{wt["scroll"]["dist1"]}</td><td class="num">{wt["null"]["dist1"]["mean"]:.1f}</td><td class="num">{wt["null"]["dist1"]["frac_ge"]:.2f}</td></tr>
<tr><td>words that are an anagram of a dictionary word</td><td class="num">{wt["scroll"]["anagram"]}</td><td class="num">{wt["null"]["anagram"]["mean"]:.1f}</td><td class="num">{wt["null"]["anagram"]["frac_ge"]:.2f}</td></tr>
<tr><td>words that read as a dictionary word backwards</td><td class="num">{wt["scroll"]["reversed"]}</td><td class="num">{wt["null"]["reversed"]["mean"]:.1f}</td><td class="num">{wt["null"]["reversed"]["frac_ge"]:.2f}</td></tr></table>
<p>Hits: KI and OS are short &ldquo;words&rdquo; in the list; REDNIM&rarr;REMIND, OS&rarr;SO, DEY&rarr;DYE, KI&rarr;IK are anagrams; QUEY is one letter from QUAY or QUERY (and is itself a Scots word for a heifer). The scroll sits at or below gibberish on every measure, so nothing points to a word-by-word disguise.</p>
<h3>Which language does it resemble?</h3>
{lang_chart()}
<p class="small">For each AZdecrypt 5-gram model: the scroll&rsquo;s score against 2,000 shuffles of its own letters, as a z-score. The scroll shows weak structure in every model, most for Portuguese (z {lang["portuguese"]["scroll"]["z"]:+.1f}) and Italian/Spanish/Swedish (about +3.8), while a real English sentence reaches +9 to +12 under the two English models (ticks). That is the profile of invented, pleasant-sounding fantasy words with a Latin feel, not a natural language.</p>

<h2>6. Claims from the thread, checked</h2>
<ul>
  <li><b>ASCII 666</b> (Toni Y, 2004): A65&times;4 + Q81 + U85 + N78&times;2 + T84 = 666, correct. But {wt["ascii666"]["p_any_word_666"]:.1%} of 12-word gibberish texts contain a word summing to exactly 666, and the 666 was picked out after summing every word in both upper and lower case.</li>
  <li><b>FTL staff names</b> (Sphenx, 2020): WAYNE, NANCY, DOUG, DENNIS, MIKE, NEWTON, ANDY and BRUCE can be spelled from the scroll&rsquo;s letters (reusing letters), but JAROS needs the J that exists only in the buggy CSBwin rendering. The surnames that fail (Holder, Bell, Walker: no H or L) were left out, and {wt["propernames_spellable_frac"]:.0%} of the 1,306 names in <code>/usr/share/dict/propernames</code> can be spelled the same way.</li>
  <li><b>&ldquo;N E A R U&hellip;&rdquo; in the frequency order</b> (Jan, 2009): the counts are N8 E7 A6, then R and U tie at 4, I/O/Y at 3 and D/K/M/Q/S/W at 2. Any order within a tie is equally valid, so &ldquo;near u&rdquo; is a choice, not a signal.</li>
  <li><b>Anagrams</b>: Gandalf&rsquo;s &ldquo;Wanderer many squeaks grant an unique corbum, I do a new fine onyx key&rdquo; is an exact anagram. Paul Stevens&rsquo; dragon anagram is one N short, and demo&rsquo;s uses the bogus J. A simple randomised search found <b>{len(anag or [])} different exact anagram word-sets</b> from common English words in 90 seconds, for example:
    <ul>{"".join(f"<li class='mono'>{esc(a)}</li>" for a in ana_examples)}</ul>
    The 56 letters can be ordered in about 2<sup>{bits_transp:.0f}</sup> ways, far more than English redundancy can pin down, so no anagram can be proven to be <i>the</i> answer.</li>
  <li><b>Ox-plough (boustrophedon) &ldquo;Gorean&rdquo; reading</b> (Gandalf, 2010), <b>six-letter blocks</b> (beowuuf), <b>every n-th letter</b>, <b>Josephus counting</b>, <b>layout columns</b>: all in section 4, no reading.</li>
  <li><b>Gor coin + magnifier</b> (Sophia, 2006): the coin motto &ldquo;Danger thus reveals its face&rdquo; (with and without GOR) as running key, keyword and autokey primer: nothing (section 3).</li>
</ul>

<h2>7. What 56 letters can and cannot decide</h2>
<p>Unicity distance: roughly how many letters a cipher needs before only one meaningful decryption remains (key bits &divide; ~3.2 bits of English redundancy per letter).</p>
<table class="fam"><tr><th>System</th><th class="num">key bits</th><th class="num">letters needed</th><th>decidable from 56?</th><th>here</th></tr>{u_rows()}</table>
<p>Everything decidable has been tested and fails. What remains (an anagram, a private word list, a codebook) is undecidable by construction: given only the scroll, every proposed solution in those families is as good as every other. The only route to a real answer is outside evidence, such as Andy Jaros&rsquo;s CSB puzzle notes, an FTL design document, or a developer remembering what the cut puzzle was.</p>

<h2>8. Workbench: encoder / decoder</h2>
<div class="card wb" id="wb">
  <div class="row"><label for="wbin">Text</label><button id="wbreset" type="button">reset to scroll</button></div>
  <textarea id="wbin" rows="3" spellcheck="false">GRYNIX ERNUM QUEY KI SKEBOW REDNIM U OS DEY WEFNA ENOCARN AQUANTANA</textarea>
  <div class="row">
    <label for="fam">Family</label>
    <select id="fam">
      <option value="caesar">Caesar shift</option><option value="affine">Affine</option><option value="atbash">Atbash</option>
      <option value="revw">Reverse each word</option><option value="reva">Reverse whole text</option>
      <option value="vc">Vowel-ring / consonant-ring shift</option><option value="kb">Keyboard layout swap</option>
      <option value="vig">Vigen&egrave;re / Beaufort</option><option value="auto">Autokey</option><option value="run">Running key</option>
      <option value="rail">Rail fence</option><option value="col">Columnar</option><option value="route">Route / spiral</option>
    </select>
    <label><input type="radio" name="dir" value="dec" checked> decrypt</label><label><input type="radio" name="dir" value="enc"> encrypt</label>
  </div>
  <div class="row" id="params"></div>
  <div class="out" id="wbout"></div>
  <div class="meter" id="meter" title="English-likeness: character-trigram score per character"><div class="fill" id="mfill"></div></div>
  <div class="row"><span class="small" id="mval"></span><button id="bf" type="button">brute-force this family (top 8)</button></div>
  <div class="bf" id="bfout"></div>
  <p class="small">Highlighted output = words in a 10,000-word list. The meter is a character-trigram model with word breaks, with markers for English prose, English-sounding gibberish, the scroll as written and Vigen&egrave;re-type ciphertext. Transposition families work on the letters and keep the input&rsquo;s word lengths for display.</p>
</div>

<h3>Anagram checker</h3>
<div class="card wb">
  <p class="small">Type a proposed anagram solution. It is checked letter by letter against the scroll&rsquo;s 56 letters (the real text, without the bogus J).</p>
  <textarea id="anin" rows="2" spellcheck="false">Wanderer many squeaks grant an unique corbum I do a new fine onyx key</textarea>
  <div id="anres" class="row"></div>
  <div class="pool" id="anpool"></div>
</div>

<h2>Method notes and files</h2>
<ul class="small">
  <li>Language models: interpolated character 5-gram (A&ndash;Z + word break) from a 545 KB English corpus; AZdecrypt <code>5-grams_english_jarlve_reddit_v1912</code> and the <code>Languages/</code> wortschatz models for spaceless scoring. Word lists: Norvig-style 60k frequency list, macOS <code>web2</code> and <code>propernames</code>.</li>
  <li>Every negative result is paired with planted controls that the same search solves, and with texts carrying no message (English-sounding Markov gibberish with the scroll&rsquo;s word lengths, or shuffles of its own letters).</li>
  <li>Scripts in <code>work/</code>: <code>dump_texts.py</code> (decodes the dungeon text table), <code>profile.py</code>, <code>monosub_csp.py</code> + <code>csp_null.py</code> + <code>csp_control.py</code>, <code>sa_monosub.py</code>, <code>keyfamilies.py</code>, <code>transpo.py</code>, <code>wordtests.py</code>, <code>langprofile.py</code>, <code>anagrams.py</code>, <code>extras.py</code>, <code>jsmodel.py</code>, <code>build_report.py</code>. Results: <code>work/out_*.json</code>. Forum text was saved locally as <code>work/forum_t22748.txt</code> / <code>forum_t31384.txt</code> (git-ignored; read the original topics at the links above). The game files are not included: <code>dump_texts.py</code> takes the path to <code>csbgame2.dat</code> from the CSBwin download.</li>
  <li>Game data: CSBwin distribution by Paul R. Stevens (<a href="http://www.dianneandpaul.net/CSBwin/Games/CSB_Description.html">dianneandpaul.net</a>). Version differences and the Retelle quote: <a href="http://dmweb.free.fr/?q=node/249">dmweb.free.fr</a> (Christophe Fontanel). FTL names graphic: Sphenx, 2020 (<code>img/dm_grynix.png</code>).</li>
</ul>

<h2>Thread digest</h2>
<details open><summary>Main ideas from the two forum topics, and where they stand now</summary>
{digest_table()}
</details>
</main>
<script>
const MODEL = {json.dumps({'lm': jsm['lm'], 'ref': jsm['ref']})};
const DICT = new Set({json.dumps(jsm['dict'])});
const RUNTEXTS = {json.dumps({'Gor coin motto': 'DANGERTHUSREVEALSITSFACE', 'GOR + motto': 'GORDANGERTHUSREVEALSITSFACE', 'CSB dungeon texts': ''.join(c for c in ' '.join(t['text'] for t in texts if t['offset'] not in (15062, 14960, 15226)) if c.isalpha())})};
const SCROLL = 'GRYNIX ERNUM QUEY KI SKEBOW REDNIM U OS DEY WEFNA ENOCARN AQUANTANA';
</script>
<script src="workbench.js"></script>
</body>
</html>
'''
open(os.path.join(R, 'index.html'), 'w').write(page)
print('wrote', os.path.join(R, 'index.html'), len(page))
