"""Build ../index.html from the saved Reddit JSON, the decoders and the results/*.txt logs.
Run: /opt/homebrew/bin/python3.11 build_report.py
(Template placeholders look like @@NAME@@; no Liquid braces are emitted.)"""
import json, os, re, html, datetime, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from decode_solved import caesar, autokey
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, '..')
def J(p): return json.load(open(os.path.join(ROOT, p)))
def R(p):
    f = os.path.join(ROOT, 'results', p)
    return open(f).read() if os.path.exists(f) else '(not run yet)'
E = html.escape
P = {p['id']: p for p in J('src/reddit/arcticshift_posts_author_Beileag.json')['data']}
DEL = {p['id']: p for p in J('src/reddit/arcticshift_deleted_Beileag_posts.json')['data']}
def utc(t): return datetime.datetime.fromtimestamp(int(t), datetime.timezone.utc).strftime('%Y-%m-%d %H:%M')

# ---------- decoded texts ----------
genesis = ''.join(chr(int(h, 16)) for h in re.findall(r'&#x([0-9a-fA-F]+);', P['eaf17p']['selftext']))
salv = caesar(P['eaf1t4']['selftext'], 14)
labour = caesar(P['eaf5az']['selftext'], 4)
unv_ct = P['eau3cw']['selftext']
unv = autokey(unv_ct, 'SIXTYFOUR')
vici = open(os.path.join(ROOT, 'src/forest_7z/Vici.txt')).read().strip()
pater = P['eaus0l']['selftext'].replace('\xa0', ' ')
collab = P['eb2m61']['selftext']

# ---------- catalogue ----------
STATUS = {
    'eaf17p': ('solved', 'HTML hex character entities'),
    'eaf1t4': ('solved', 'Caesar +12 (decode ROT14)'),
    'eaf1wn': ('partial', 'QR code &rarr; qrco.de/bbMVi5 (link dead)'),
    'eaf2h0': ('partial', 'QR code &rarr; qrco.de/bbMVgD (link dead)'),
    'eaf5az': ('solved', 'Caesar +22 (decode ROT4)'),
    'eau3cw': ('solved', 'Vigen&egrave;re autokey, primer SIXTYFOUR'),
    'eaus0l': ('open', 'transposition of 171 characters; unsolved'),
    'eb033y': ('partial', 'QR code &rarr; qrco.de/bbMZME (link dead)'),
    'eb2m61': ('ident', 'scrambled privnote.com link; order unrecovered'),
    'eb70yb': ('solved', 'JPEG + appended 7z &rarr; Vici.rtf (new)'),
    'eb7s5h': ('open', 'title is a 14-letter scramble; body removed'),
    'ebatlb': ('open', 'scramble of 21 letters; unsolved'),
}
ANCH = {'eaf17p': 'p-genesis', 'eaf1t4': 'p-salvation', 'eaf1wn': 'p-qr', 'eaf2h0': 'p-qr', 'eaf5az': 'p-labour', 'eau3cw': 'p-unveiled',
        'eaus0l': 'p-pater', 'eb033y': 'p-qr', 'eb2m61': 'p-collab', 'eb70yb': 'p-forest', 'eb7s5h': 'p-itrsiv', 'ebatlb': 'p-beckoning'}
BADGE = {'solved': '<span class="b ok">solved</span>', 'partial': '<span class="b part">decoded, target lost</span>', 'open': '<span class="b open">unsolved</span>', 'ident': '<span class="b part">partly identified</span>'}
rows = []
for i in sorted(P, key=lambda i: P[i]['created_utc']):
    p = P[i]; st, how = STATUS[i]
    body = p.get('selftext') or ''
    if p['url'].startswith('https://i.redd.it/'): body = '[image ' + p['url'].rsplit('/', 1)[1] + ']'
    short = body.replace('\xa0', ' ')
    if len(short) > 70: short = short[:67] + '...'
    rows.append('<tr><td class="mono nw">%s</td><td>r/%s</td><td><a href="#%s">%s</a></td><td class="mono sm">%s</td><td class="nw">%s</td><td class="sm">%s</td><td class="num">%d</td></tr>' % (
        utc(p['created_utc']), E(p['subreddit']), ANCH[i], E(p['title']), E(short), BADGE[st], how, p['num_comments']))
CATALOGUE = '\n'.join(rows)
drows = []
for i in sorted(DEL, key=lambda i: DEL[i]['created_utc']):
    p = DEL[i]
    kind = 'image ' + p['url'].rsplit('/', 1)[1] if 'i.redd.it' in p['url'] else 'text post'
    drows.append('<tr><td class="mono nw">%s</td><td class="mono">%s</td><td>%s</td><td class="sm">%s</td></tr>' % (utc(p['created_utc']), i, E(p['title']), kind))
DELETED = '\n'.join(drows)

# ---------- key tables ----------
A = 'abcdefghijklmnopqrstuvwxyz'
def caesar_table(enc_shift):
    top = ''.join('<th>%s</th>' % c for c in A.upper())
    ct = ''.join('<td>%s</td>' % A[(i + enc_shift) % 26].upper() for i in range(26))
    return '<table class="kt"><tr><th class="rl">plain</th>%s</tr><tr><th class="rl">cipher</th>%s</tr></table>' % (top, ct)
def caesar_table_inv(enc_shift):
    top = ''.join('<th>%s</th>' % c for c in A.upper())
    pt = ''.join('<td>%s</td>' % A[(i - enc_shift) % 26].upper() for i in range(26))
    return '<table class="kt"><tr><th class="rl">cipher</th>%s</tr><tr><th class="rl">plain</th>%s</tr></table>' % (top, pt)
hexchars = sorted(set(genesis))
HEXTABLE = ''
for i in range(0, len(hexchars), 12):
    ch = hexchars[i:i + 12]
    HEXTABLE += '<table class="kt"><tr><th class="rl">entity</th>%s</tr><tr><th class="rl">char</th>%s</tr></table>' % (
        ''.join('<td class="sm">&amp;#x%x;</td>' % ord(c) for c in ch), ''.join('<td>%s</td>' % ('&#9251;' if c == ' ' else E(c)) for c in ch))
# autokey keystream table
letters_ct = [c for c in unv_ct if c.isalpha()]; letters_pt = [c for c in unv if c.isalpha()]
ks = list('SIXTYFOUR') + [c.upper() for c in letters_pt]
cells = []
for n, (c, k, p) in enumerate(zip(letters_ct, ks, letters_pt)):
    cls = 'pr' if n < 9 else 'fb'
    cells.append('<span class="ak %s" data-n="%d"><b>%s</b><i>%s</i><u>%s</u></span>' % (cls, n, c.upper(), k, p.upper()))
AUTOKEY_STRIP = ''.join(cells)

# ---------- Collaboration inventory ----------
from collections import Counter
cc = Counter(collab.strip()); kc = Counter('https://privnote.com/#')
left = sorted((cc - kc).elements())
COLLAB_LEFT = ' '.join(left)

TEMPLATE = open(os.path.join(HERE, 'report_template.html')).read()
rep = {
    'CATALOGUE': CATALOGUE, 'DELETED': DELETED,
    'GENESIS_CT': E(P['eaf17p']['selftext']), 'GENESIS_PT': E(genesis), 'HEXTABLE': HEXTABLE,
    'SALV_CT': E(P['eaf1t4']['selftext']), 'SALV_PT': E(salv), 'SALV_TAB': caesar_table(12), 'SALV_TABI': caesar_table_inv(12),
    'LAB_CT': E(P['eaf5az']['selftext']), 'LAB_PT': E(labour), 'LAB_TAB': caesar_table(22), 'LAB_TABI': caesar_table_inv(22),
    'UNV_CT': E(unv_ct.strip()), 'UNV_PT': E(unv.strip()), 'AUTOKEY_STRIP': AUTOKEY_STRIP,
    'PATER_CT': E(pater.strip()).replace('  ', '␣␣'), 'COLLAB_CT': E(collab.strip()), 'COLLAB_LEFT': E(COLLAB_LEFT),
    'BECK_CT': E(P['ebatlb']['selftext']), 'ITRS_T': E(P['eb7s5h']['title']),
    'VICI': E(vici),
    'R_SOLVED': E(R('solved_plaintexts.txt')), 'R_QR': E(R('qr_decoded.txt')), 'R_CARVE': E(R('forest_carve.txt')), 'R_7Z': E(R('forest_7z_listing.txt')),
    'R_COLLAB': E(R('collab_crib_search.txt')), 'R_PATER': E(R('pater_search_stdout.txt')), 'R_PATER_SA': E(R('pater_columnar_sa_stdout.txt')),
    'R_ANAG': E(R('short_anagrams.txt')), 'R_SHORT': E(R('short_scan.txt')),
    'JS_UNV': json.dumps(unv_ct.strip()), 'JS_SALV': json.dumps(P['eaf1t4']['selftext']), 'JS_LAB': json.dumps(P['eaf5az']['selftext']),
    'JS_GEN': json.dumps(P['eaf17p']['selftext']), 'JS_PATER': json.dumps(pater.strip()), 'JS_COLLAB': json.dumps(collab.strip()),
}
out = TEMPLATE
for k, v in rep.items():
    out = out.replace('@@%s@@' % k, v)
left_ph = re.findall(r'@@[A-Z_]+@@', out)
assert not left_ph, left_ph
assert '{{' not in out and '{%' not in out, 'Liquid-unsafe braces'
open(os.path.join(ROOT, 'index.html'), 'w').write(out)
print('wrote index.html', len(out))
