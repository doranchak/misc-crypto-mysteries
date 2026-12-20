"""Blind search: which (wrong code page, right code page) pair turns the
sharedStrings back into language?  For every single-byte codec G that can
encode all the stored characters, and every single-byte codec T, decode
G-bytes as T and score the result as Russian.
Prints scores only (no raw candidate dumps except the winner's first 60 chars).
Usage: python3 -I codepage_search.py <shared_strings_decoded.json> <out.txt>
"""
import sys, json, math, codecs, encodings.aliases
data = json.load(open(sys.argv[1]))
raw = '\n'.join(x['raw'] for x in data)

# Russian letter frequencies (%), standard table (Wikipedia / Lebedev corpus)
RU = dict(zip('оеаинтсрвлкмдпуяызьбгчйхжшюцщэфъё',
    [10.97,8.45,8.01,7.35,6.70,6.26,5.47,4.73,4.54,4.40,3.49,3.21,2.98,2.81,2.62,2.01,1.90,1.65,1.74,1.59,1.70,1.44,1.21,.97,.94,.73,.64,.48,.36,.32,.26,.04,.04]))
tot = sum(RU.values())
LP = {k: math.log(v / tot) for k, v in RU.items()}
FLOOR = math.log(1e-5)

def score(t):
    na = [c for c in t if ord(c) > 127]
    if not na: return -99, 0, 0
    cyr = sum('Ѐ' <= c <= 'ӿ' for c in na)
    lp = sum(LP.get(c.lower(), FLOOR) for c in na) / len(na)
    # case flips inside words: lower->upper transitions among letters
    flips = 0; words = 0
    for w in t.split():
        letters = [c for c in w if c.isalpha()]
        words += 1
        flips += sum(1 for a, b in zip(letters, letters[1:]) if a.islower() and b.isupper())
    return lp, cyr / len(na), flips

names = sorted({v for v in encodings.aliases.aliases.values()} | {'cp437','cp720','cp737','cp775','cp850','cp852','cp855','cp856','cp857','cp858','cp860','cp861','cp862','cp863','cp864','cp865','cp866','cp869','cp874','cp875','cp1006','cp1125','cp1250','cp1251','cp1252','cp1253','cp1254','cp1255','cp1256','cp1257','cp1258','koi8_r','koi8_u','koi8_t','kz1048','mac_cyrillic','mac_greek','mac_roman','mac_latin2','iso8859_5','ptcp154','hp_roman8','mac_turkish','mac_iceland','mac_croatian','mac_romanian','mac_farsi','mac_arabic','tis_620'})
single = []
for n in names:
    try:
        c = codecs.lookup(n)
        b = bytes(range(256)).decode(n, 'replace')
        if len(b) == 256 and len('\u00e9'.encode(n, 'replace')) == 1 and len('\u0416'.encode(n, 'replace')) == 1: single.append(c.name)
    except Exception:
        pass
single = sorted(set(single))
glyph_pages = []
for g in single:
    try:
        raw.encode(g); glyph_pages.append(g)
    except Exception:
        pass
rows = []
for g in glyph_pages:
    bts = raw.encode(g)
    for t in single:
        try:
            dec = bts.decode(t)
        except Exception:
            continue
        lp, cyr, flips = score(dec)
        rows.append((lp, cyr, flips, g, t, dec))
rows.sort(key=lambda r: (-r[1], -r[0], r[2]))
out = ['single-byte codecs tested: %d' % len(single),
       'codecs that can encode every stored character (candidate "wrong" pages): ' + ', '.join(glyph_pages),
       'pairs tested: %d' % len(rows), '',
       'rank  wrong->right            Cyrillic%   logP/char  in-word case flips']
for i, (lp, cyr, flips, g, t, dec) in enumerate(rows[:25]):
    out.append('%3d   %-10s -> %-12s %6.1f%%   %7.3f    %d' % (i + 1, g, t, 100 * cyr, lp, flips))
out.append('')
# distinct decodings among the top: does the right page matter beyond cp1251?
best = rows[0]
same = [(r[3], r[4]) for r in rows if r[5] == best[5]]
out.append('pairs giving output identical to the best one: ' + ', '.join('%s->%s' % s for s in same))
out.append('best output starts: ' + best[5].split('\n')[1][:60])
used = sorted({b for b in raw.encode('cp437') if b > 127})
out.append('high bytes used (%d): %s' % (len(used), ' '.join('%02X' % b for b in used)))
open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
print('\n'.join(out))
# the natural alternative guesses, for the negative-results table
extra = ['', 'selected alternatives (wrong page cp437):', 'right page     Cyrillic%  logP/char  case flips  rank']
for t in ['cp1251', 'cp866', 'koi8_r', 'iso8859_5', 'mac_cyrillic', 'cp855', 'cp1252', 'cp1253', 'cp1250']:
    for i, r in enumerate(rows):
        if r[3] == 'cp437' and codecs.lookup(r[4]).name == codecs.lookup(t).name:
            extra.append('%-14s %6.1f%%   %7.3f    %4d      %d' % (r[4], 100 * r[1], r[0], r[2], i + 1))
            break
open(sys.argv[2], 'a').write('\n'.join(extra) + '\n')
print('\n'.join(extra))
# multi-byte checks for the negative-results section
mb = ['', 'multi-byte checks:']
b437 = raw.encode('cp437')
try:
    b437.decode('utf-8'); mb.append('cp437 bytes ARE valid UTF-8')
except UnicodeDecodeError as e:
    mb.append('cp437 bytes are not valid UTF-8 (first error at byte %d)' % e.start)
for a, b in [('utf-8', 'cp1251'), ('utf-8', 'latin-1'), ('utf-8', 'cp866'), ('utf-8', 'koi8_r')]:
    dec = raw.encode(a).decode(b, 'replace')
    lp, cyr, flips = score(dec)
    mb.append('raw.encode(%s).decode(%s): Cyrillic %.1f%%, logP %.3f, flips %d' % (a, b, 100 * cyr, lp, flips))
open(sys.argv[2], 'a').write('\n'.join(mb) + '\n')
print('\n'.join(mb))
