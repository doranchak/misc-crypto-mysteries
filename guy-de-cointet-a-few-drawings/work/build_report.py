"""Build index.html for the 'A Few Drawings' report from the results/*.json files.
Usage (from the report folder): python3.11 -I work/build_report.py
"""
import json, re, html, collections

T = json.load(open('results/transcript_op.json'))
S = json.load(open('results/segments.json'))
PF = json.load(open('results/page_features.json'))
BL = json.load(open('results/baseline.json'))
KS = json.load(open('results/key_search.json'))
NU = json.load(open('results/numbers.json'))
ST = json.load(open('results/stats.json'))
LIT = json.load(open('results/literature_snippets.json'))

E = html.escape

# ---------------------------------------------------------------- captions and their sources
VENUS = 'Leopold von Sacher-Masoch, <i>Venus in Furs</i> (1870), English translation by Fernanda Savage (1921), <a href="https://www.gutenberg.org/ebooks/6852">Project Gutenberg #6852</a>'
CAPINFO = {
 'WITH PLEASURE THE WAITRESS REPEATS:': ('not traced', ''),
 'HOW WISE SHE IS!': ('not traced', ''),
 'I WONDER WHERE I HAVE SEEN A PHOTOGRAPH LIKE THAT BEFORE.': ('not traced', ''),
 'WHAT SOLEMNITY!': ('traced', VENUS + ': "What solemnity! What music round about! A nightingale sobs."'),
 'WHAT AN INCIDENT!': ('not traced', 'not in <i>Venus in Furs</i> (checked)'),
 'OH, WHAT A WOMAN!': ('traced', VENUS + ': "No, this time it is merely the widow&mdash;and yet&mdash;Venus-oh, what a woman!"'),
 "IT'S ENOUGH TO MAKE YOU WEEP.": ('not traced', 'a common phrase'),
 'DEAR ROBERTA,': ('not traced', 'letter frame: "Dear Roberta," &hellip; "Lewis"'),
 'LEWIS': ('not traced', 'signature of the letter'),
 'MEANWHILE LITTLE SOPHIE...': ('not traced', 'Sophie Rummel is de Cointet\'s invented painter of 1974 (<i>The Paintings of Sophie Rummel</i>); the link is a guess'),
 '(IT WAS SOMETIME LAST SUMMER).': ('not traced', ''),
 'AT THAT MOMENT THE SUN BROKE FROM BEHIND CLOUDS. THE HIGH GRANITE STAIRCASE GLEAMED.': ('traced', 'Yukio Mishima, <i>Forbidden Colors</i> (English translation by Alfred H. Marks, 1968), p. 326 (<a href="https://archive.org/details/forbiddencolors00mish/page/326/mode/2up?q=%22the+sun%22">archive.org</a>); found by Matthew Brown (Cipherbrain, 19 Jan 2022) and u/YefimShifrin'),
 'FROM THEN ON, HOW CLEAR EVERYTHING BECOMES!': ('own stock', 'passage no. 3 of the typed <i>CIZEGHOH TUR</i> script (de Cointet\'s 1973 <i>Huzo Lumnst</i> performance) pasted into his 1975 notebook "Beige (Frederick Rummel)" (<a href="src/guydecointet-org/notebook-341/GDC_carnet_1975_BeigeFrederickRummel_341_8.jpg">photo</a>); first source not traced'),
 "I SAY IT'S FINISHED, AND SO IT IS. BUT I MAY STILL ADD MORE THINGS TO IT AS TIME GOES ON.": ('not traced', ''),
 "I WOULDN'T MIND ADDING A FEW MORE STORIES. THOUGH IT'S PLENTY LONG ENOUGH AS IS.": ('not traced', ''),
 'IS SHE LAUGHING AT ME?': ('traced', VENUS + ': "I hear her laugh. Is she laughing at me?"'),
 'I STAND DUMBFOUNDED AND STARE AT HER IN AMAZEMENT.': ('traced', VENUS + ': "I stand dumbfounded and stare at her in amazement; again an indescribable fear seizes hold of me"'),
 'HOW BEAUTIFUL! SAID THE HANDSOME YOUNG MAN WITH TEARS IN HIS EYES.': ('not traced', ''),
 'IN A FRENZY OF CURIOSITY THE HAPPY MOTHER TRIES HARD TO SEE:': ('not traced', 'quoted by Kostelanetz (1993) as the opening of one page of the book'),
 'AND BEHIND THE BEDROOM DOOR:': ('not traced', ''),
 'AFTER WHICH A LOVE FOR SOLITUDE DEVELOPED IN HIM.': ('not traced', 'this page is reproduced in the MOCA catalogue <i>Summer 1985</i>'),
 'THERE IS NOT MUCH ELSE TO TELL YOU THAT CAN BE CONVENIENTLY WRITTEN.': ('traced', 'the Lawrence Durrell &ndash; Henry Miller correspondence (found by u/YefimShifrin, who cites <i>The Durrell-Miller Letters, 1935-1980</i>; since the book is from 1975, de Cointet must have read it in the earlier <i>A Private Correspondence</i>, 1963 &mdash; not checked)'),
 'THEN, THE CAT JUMPED TO THE GROUND AND SLIPPED AWAY IN THE DIRECTION OF THE HOTEL.': ('not traced', ''),
 'I CAN NO LONGER FIND MY WAY.': ('traced', VENUS + ': "I can no longer find my way, I wander about utterly confused, with cold drops of perspiration on the forehead."'),
 'I WANDER ABOUT UTTERLY CONFUSED.': ('traced', VENUS),
 'FINALLY I STAND STILL, AND ENGAGE IN A SHORT MONOLOGUE:': ('traced', VENUS + ': "Finally I stand still, and engage in a short monologue. It runs&mdash;well&mdash;one is either very polite to one\'s self or very rude. I say to myself: &lsquo;Donkey!&rsquo;" In the novel the monologue is that one word; de Cointet put about 180 letters of pseudo-text in its place.'),
}

# ---------------------------------------------------------------- page runs for the visualizer
def page_runs(p):
    raw = T[p]
    caps = S[p]['captions']
    # normalized string with map back to raw indices
    norm, imap = [], []
    i = 0
    while i < len(raw):
        ch = raw[i]
        if ch == '-' and i + 1 < len(raw) and raw[i + 1] == '\n':
            i += 2; continue
        if ch.isspace():
            if norm and norm[-1] != ' ':
                norm.append(' '); imap.append(i)
            i += 1; continue
        norm.append(ch); imap.append(i); i += 1
    ns = ''.join(norm)
    mask = [-1] * len(raw)
    for ci, c in enumerate(caps):
        k = ns.find(c)
        if k < 0:
            raise SystemExit('caption not found %s %s' % (p, c))
        a, b = imap[k], imap[k + len(c) - 1]
        for j in range(a, b + 1):
            mask[j] = ci
    lines = []
    cur = []; prev = None
    for j, ch in enumerate(raw):
        if ch == '\n':
            if cur: lines.append(cur)
            else: lines.append([])
            cur = []; prev = None; continue
        if mask[j] >= 0:
            kind = 'c%d' % mask[j]
        elif ch.isalpha():
            kind = 'L'
        elif ch.isdigit():
            kind = 'D'
        else:
            kind = 'O'
        if cur and cur[-1][0] == kind and kind[0] == 'c':
            cur[-1][1] += ch
        elif cur and cur[-1][0] == 'O' and kind == 'O':
            cur[-1][1] += ch
        else:
            cur.append([kind, ch])
    if cur: lines.append(cur)
    return lines

pages = {}
for p in sorted(T):
    caps = S[p]['captions']
    pages[p] = {
        'lines': page_runs(p),
        'caps': [{'t': c, 'status': CAPINFO[c][0], 'src': CAPINFO[c][1]} for c in caps],
        'feat': PF['pages'].get(p),
        'num': {k: NU[p][k] for k in ('groups', 'digits', 'adj_rate', 'pair_ioc')} if p in NU else None,
        'letters': S[p]['letters'],
    }
OFFICIAL = {'01': 'img/p01_official.jpg', '10': 'img/p10_official_rot.jpg', '15': 'img/p15_official.jpg'}

allL = ''.join(S[p]['letters'] for p in sorted(S))
cnt = collections.Counter(allL)
ENG = dict(zip('ABCDEFGHIJKLMNOPQRSTUVWXYZ', [8.17,1.49,2.78,4.25,12.70,2.23,2.02,6.09,6.97,0.15,0.77,4.03,2.41,6.75,7.51,1.93,0.10,5.99,6.33,9.06,2.76,0.98,2.36,0.15,1.97,0.07]))
FREQ = [{'l': k, 'n': cnt[k], 'pct': round(100 * cnt[k] / len(allL), 2), 'eng': ENG[k]} for k in 'ABCDEFGHIJKLMNOPQRSTUVWXYZ']
DATA = {'pages': pages, 'official': OFFICIAL, 'freq': FREQ, 'nletters': len(allL)}

# ---------------------------------------------------------------- tables
def baseline_table():
    rows = []
    names = list(BL)
    for n in names:
        v = BL[n]
        cls = ' class="obs"' if n.startswith('observed') else ''
        label = 'A Few Drawings (13 letter pages, 3,644 letters; the 18 letters of p. 09 left out)' if n.startswith('observed') else n
        sd = (' <span class="muted">&plusmn;%.2f</span>' % v['sd_dbl']) if 'sd_dbl' in v else ''
        rows.append('<tr%s><td>%s</td><td class="n">%.4f</td><td class="n">%.2f%%%s</td><td class="n">%.2f</td><td class="n">%.2f</td><td class="n">%.1f%%</td></tr>' % (
            cls, E(label), v['ioc'], v['dbl'], sd, v['pvv'], v['pvc'], v['jqxz']))
    return '\n'.join(rows)

def page_table():
    rows = []
    for p, v in PF['pages'].items():
        rows.append('<tr><td>%s</td><td class="n">%d</td><td class="n">%.4f</td><td class="n">%d</td><td class="n">%.1f%%</td><td class="n">%.2f</td><td class="n">%.2f</td><td class="n">%.1f%%</td></tr>' % (
            p, v['n'], v['ioc'], v['doubles'], v['vowels_pct'], v['pvv'], v['pvc'], v['jqxz_pct']))
    a = PF['all']
    rows.append('<tr class="obs"><td>all</td><td class="n">%d</td><td class="n">%.4f</td><td class="n">%d</td><td class="n">%.1f%%</td><td class="n">%.2f</td><td class="n">%.2f</td><td class="n">%.1f%%</td></tr>' % (
        a['n'], a['ioc'], a['doubles'], a['vowels_pct'], a['pvv'], a['pvc'], a['jqxz_pct']))
    return '\n'.join(rows)

def key_table():
    rows = []
    for p, v in KS.items():
        r = v['page']
        bv = max(r['vig'].items(), key=lambda kv: kv[1][0])
        ek = r['every_k']
        rows.append('<tr><td>%s</td><td class="n">%d</td><td class="n">%.2f</td><td class="n">%.2f</td><td class="n">%.2f <span class="muted">(+%d)</span></td><td class="n">%.2f <span class="muted">(p%s)</span></td><td class="n">%.2f</td><td class="n">%.2f <span class="muted">(%d/%d)</span></td><td class="n ctl">%.2f</td><td class="n ctl">%.2f</td><td class="n ctl">%.2f</td><td class="n ctl">%.2f</td></tr>' % (
            p, v['n'], r['plain'], r['reversed'], r['caesar'][0], r['caesar'][1], bv[1][0], bv[0], r['mono'][0], ek[0], ek[1], ek[2],
            v['control_english_plain'], v['control_english_vig5_solved'], v['control_english_mono_solved'], v['shuffled_best_vig']))
    return '\n'.join(rows)

def num_table():
    rows = []
    for p in ['01', '04', '05', '09', '11', '13', '15', '16', '20']:
        v = NU[p]
        gl = ', '.join('%s:%d' % (k, c) for k, c in v['group_lengths'].items())
        extra = ''
        if 'two_digit' in v:
            t = v['two_digit']; extra = '%d repeats (uniform 10&ndash;99: %.1f, 90%% range %d&ndash;%d)' % (t['repeats'], t['uniform_10_99_mean'], t['uniform_5_95pct'][0], t['uniform_5_95pct'][1])
        rows.append('<tr><td>%s</td><td class="n">%d</td><td class="n">%d</td><td class="mono small">%s</td><td class="n">%.3f</td><td class="n">%.4f</td><td class="small">%s</td></tr>' % (
            p, v['groups'], v['digits'], gl, v['adj_rate'], v['pair_ioc'], extra))
    t = NU['total']
    rows.append('<tr class="obs"><td>all</td><td></td><td class="n">%d</td><td></td><td class="n">%.3f</td><td></td><td class="small">random digits: 0.100 adjacent repeats, pair IoC 0.0100</td></tr>' % (t['digits'], t['rate']))
    return '\n'.join(rows)

def freq_table():
    rows = []
    for f in sorted(FREQ, key=lambda f: -f['n']):
        rows.append('<tr><td class="L">%s</td><td class="n">%d</td><td class="n">%.2f%%</td><td class="n">%.2f%%</td><td class="n">%+.2f</td></tr>' % (f['l'], f['n'], f['pct'], f['eng'], f['pct'] - f['eng']))
    return '\n'.join(rows)

def digit_table():
    d = ST['digits']; tot = sum(d.values())
    return ''.join('<tr><td class="L">%s</td><td class="n">%d</td><td class="n">%.1f%%</td></tr>' % (k, v, 100 * v / tot) for k, v in d.items())

def caption_table():
    rows = []
    for p in sorted(S):
        for c in S[p]['captions']:
            st, src = CAPINFO[c]
            badge = {'traced': '<span class="b good">traced</span>', 'own stock': '<span class="b blue">de Cointet\'s own stock</span>', 'not traced': '<span class="b">not traced</span>'}[st]
            rows.append('<tr><td>%s</td><td class="cap">%s</td><td>%s</td><td class="small">%s</td></tr>' % (p, E(c), badge, src))
    return '\n'.join(rows)

def transcript_block():
    out = []
    for p in sorted(T):
        out.append('<div class="tp"><div class="tph">p. %s</div><pre>%s</pre></div>' % (p, E(T[p])))
    return '\n'.join(out)

lit = LIT
hicks = '<br>'.join('&ldquo;%s&rdquo;' % E(s) for s in lit['hicks_1985_interview']['snippets'])

tpl = open('work/report_template.html', encoding='utf-8').read()
out = (tpl.replace('%%DATA%%', json.dumps(DATA, ensure_ascii=False, separators=(',', ':')))
          .replace('%%BASELINE%%', baseline_table())
          .replace('%%PAGETABLE%%', page_table())
          .replace('%%KEYTABLE%%', key_table())
          .replace('%%NUMTABLE%%', num_table())
          .replace('%%FREQTABLE%%', freq_table())
          .replace('%%DIGITTABLE%%', digit_table())
          .replace('%%CAPTABLE%%', caption_table())
          .replace('%%TRANSCRIPT%%', transcript_block())
          .replace('%%HICKS%%', hicks)
          .replace('%%NLETTERS%%', format(len(allL), ','))
          .replace('%%NDIGITS%%', format(sum(ST['digits'].values()), ',')))
assert '%%' not in out, re.findall(r'%%\w+%%', out)
open('index.html', 'w', encoding='utf-8').write(out)
print('index.html', len(out))
