"""List every letter of 'Giles van Harwick' (William Resould) calendared in CSP Domestic Elizabeth 1598-1601
and collect the words the editor printed in italics (= words in cipher in the manuscript).
Usage (from the report folder):  python3 -I work/entries.py
Input : results/abbyy_lines.json (work/abbyy_lines.py)
Output: results/harwick_letters.json, results/harwick_letters.tsv, results/cipher_vocabulary.tsv
"""
import json, re, os, collections

d = json.load(open(os.path.join('results', 'abbyy_lines.json')))
bypage = {v['page']: v['lines'] for v in d.values()}

def page_text(p):
    out = []
    for box, segs in bypage[p]:
        s = ''
        for txt, it, b in segs:
            s += ('\x01' + txt + '\x02') if (it and txt.strip()) else txt
        out.append(s)
    return '\n'.join(out).replace('\x02\x01', '')

# date (Old Style / New Style), printed pages, TNA shelfmark (Discovery item titles / Kaufmann 2008), editor's note
ENTRIES = [
    ('1598-01-05/15', [3],        'SP 94/6 f. 1',   'Extract, no cipher note'),
    ('1598-01-15/25', [9],        'SP 94/6 f. 2',   'Extract, no cipher note'),
    ('1598-01-20/30', [10],       'SP 94/6 f. 4',   'italics in cipher, deciphered'),
    ('1598-02-17/27', [25],       'SP 94/6 f. 10',  'italics in cipher, deciphered'),
    ('1598-03-04/14', [33],       'SP 94/6 f. 18',  'italics in cipher, deciphered'),
    ('1598-04-21/05-01', [41],    'SP 94/6 f. 44',  'italics in cipher, UNDECIPHERED (this item, catalogue no. 1006)'),
    ('1598-04-29/05-09', [43, 44], 'SP 94/6 (folio not found in Discovery)', 'Extract, no cipher note'),
    ('1598-05-27/06-06', [55, 56], 'SP 94/6 f. 74', 'passages in italics in cipher, deciphered'),
    ('1598-06-25/07-05', [65, 66], 'SP 94/6 f. 86', 'italics in cipher, deciphered'),
    ('1598-07-10/20', [70, 71],   'SP 94/6 f. 88',  'italics in cipher, deciphered'),
    ('1598-09-05/15', [91],       'SP 94/6 f. 108', 'italics in cipher, deciphered'),
    ('1598-09-20/30', [97, 98],   'SP 94/6 f. 124 (Discovery dates it "Sept. 3")', 'italics in cipher, deciphered'),
    ('1598-11-19/29', [119, 120], 'SP 94/6 f. 143', 'Extracts, no cipher note'),
    ('1598-12-06/16', [128, 129], 'SP 94/6 f. 153', 'written as a blind; Extract, no cipher note'),
    ('1599-01-26/02-05', [154, 155], 'SP 94/6 f. 192', 'Extracts, no cipher note'),
    ('1599-04-14/24', [180, 181], 'SP 94/6 f. 212', 'Extract, no cipher note'),
    ('1599-07-24', [257, 258],    'SP 12/271 no. 113', 'partly in cipher, deciphered by a key in the cipher collection of Elizabeth, No. 110'),
    ('1599-07-25', [258, 259],    'SP 12/271 no. 114', 'italics in cipher, similar to those of the previous letter'),
]
END = re.compile(r'\x01?\[\s*\x01?\s*[\^_]?\s*(?:Extract|Eodract|Spanish Corresp|Written as|\d+\s*\x01?pages?, partly|1\s*\x01?page\. The italics)', re.S)
EDITORIAL = re.compile(r'alias|alicts|alios|Extract|Corresp|italics|Italics|cipher|Written as|pages?\b|^\s*[\[{]')
# Obvious OCR garbles in the italic runs, normalised by hand (spot-checked on the page images of pp. 25, 33, 41, 71, 91).
# A run mapped to several items is split; a run mapped to [] is dropped (margin/heading debris, not text).
CLEAN = {
    'Dartmouth. I': ['Dartmouth', 'I'], 'ot English forces': ['English forces'], 'English fugi-': ['English fugitive'],
    'tive': [], 'talcen as lawful': ['taken as lawful'], 'Earl of Gumherland': ['Earl of Cumberland'],
    'shi/ps of': ['ships of'], 'vjar': ['war'], 'Dover. Flushimg': ['Dover', 'Flushing'], 'Q': [],
    'shh^e': ['shire'], 'Queen and State. * * *': ['Queen and State'], 'the Low Cowntries': ['the Low Countries'],
    'Naples and Mila/n': ['Naples and Milan'], 'Irish shi/ps trading': ['Irish ships trading'],
    'Ooniers goes': ['Coniers goes'], 'taken one of the oarracJcs': ['taken one of the carracks'],
    'conspiracy va. Engla/nd': ['conspiracy', 'England'], 'ihe Queen': ['the Queen'], 'enemies. * *': ['enemies'],
    'En^-': ['England'], 'la/nd': [], 'the King of Spain. Malynes': ['the King of Spain', 'Malynes'],
    'serva/tits': ['servants'], 'otthem': ['them'], "pi'omsion": ['provision'], "pi'inces": ['princes'],
    'Jesuit,-': ['Jesuit'], 'Tkos. Gottells': ['Thos. Cottells'], 'oiEnglcmd': ['England'],
    'Spain, the Pope': ['Spain', 'the Pope'], 'Lisbon, made a great': ['Lisbon', 'made a great'],
    'Scottish ship ior Plymouth': ['Scottish ship for Plymouth'], 'parses': ['purses'],
}

ANCHOR = {'1599-07-25': '114.'}   # p. 258 holds the end of no. 113 and the start of no. 114
rows = []
for date, pages, shelf, note in ENTRIES:
    text = '\n'.join(page_text(p) for p in pages)
    a = text.find(ANCHOR[date]) if date in ANCHOR else 0
    s = text.index('Harwi', a)
    m = END.search(text, s + 60)
    e = m.end() if m else len(text)
    close = min([i for i in (text.find(']', e), text.find('^', e), text.find('\\', e)) if i >= 0] or [len(text)])
    body = text[s:close + 1]
    runs = [re.sub(r'\s+', ' ', x).strip(' ,;.') for x in re.findall(r'\x01(.*?)\x02', body, re.S)]
    runs = [x for x in runs if x and not EDITORIAL.search(x) and not re.fullmatch(r'[\d\W]+[ldsc]?\.?', x)]
    raw = list(runs)
    runs = [y for x in runs for y in CLEAN.get(x, [x])]
    final_note = re.sub(r'\s+', ' ', re.sub(r'[\x01\x02]', '', text[m.start():close + 1])) if m else ''
    rows.append(dict(date=date, pages=(str(pages[0]) + '-' + str(pages[-1])) if len(pages) > 1 else str(pages[0]),
                     shelfmark=shelf, editor_note=note, printed_note=final_note, cipher_words=runs, raw_ocr_runs=raw))

json.dump(rows, open(os.path.join('results', 'harwick_letters.json'), 'w'), indent=1, ensure_ascii=False)
with open(os.path.join('results', 'harwick_letters.tsv'), 'w') as f:
    f.write('date_OS/NS\tCSP_pages\tshelfmark\teditor_note\tn_italic_runs\titalic_runs\n')
    for r in rows:
        f.write('\t'.join([r['date'], r['pages'], r['shelfmark'], r['editor_note'], str(len(r['cipher_words'])),
                           ' | '.join(r['cipher_words'])]) + '\n')

# vocabulary: normalised plaintext items printed in italics, counted by letter
def norm(x):
    x = x.replace("'s", '').replace('’s', '')
    return re.sub(r'\s+', ' ', x).strip(' ,;.').lower()
voc = collections.defaultdict(set)
for r in rows:
    for x in r['cipher_words']:
        voc[norm(x)].add(r['date'])
with open(os.path.join('results', 'cipher_vocabulary.tsv'), 'w') as f:
    f.write('italic_item\tn_letters\tletters\n')
    for k, v in sorted(voc.items(), key=lambda kv: (-len(kv[1]), kv[0])):
        f.write('%s\t%d\t%s\n' % (k, len(v), ', '.join(sorted(v))))
for r in rows:
    print(r['date'], r['pages'], len(r['cipher_words']), '|', r['printed_note'][:90])

# Focus: how often are 'King of Spain' and 'Ferrol' printed in italics (cipher) vs roman (clear) in each letter?
def roman_italic_counts(pages, date, term):
    text = '\n'.join(page_text(p) for p in pages)
    a = text.find(ANCHOR[date]) if date in ANCHOR else 0
    s = text.index('Harwi', a)
    m = END.search(text, s + 60)
    body = text[s:m.start() if m else len(text)]
    flat = re.sub(r'\s+', ' ', body.replace('-\n', ''))
    it = sum(len(re.findall(term, x)) for x in re.findall(r'\x01(.*?)\x02', flat))
    tot = len(re.findall(term, re.sub(r'[\x01\x02]', '', flat)))
    return it, tot - it
with open(os.path.join('results', 'focus_counts.tsv'), 'w') as f:
    f.write('date\tpages\teditor_note\tKingOfSpain_italic\tKingOfSpain_roman\tFerrol_italic\tFerrol_roman\n')
    for (date, pages, shelf, note) in ENTRIES:
        k = roman_italic_counts(pages, date, r'King\s+of\s+Spain')
        fe = roman_italic_counts(pages, date, r'Ferrol')
        f.write('%s\t%s\t%s\t%d\t%d\t%d\t%d\n' % (date, pages, note, k[0], k[1], fe[0], fe[1]))
print(open(os.path.join('results', 'focus_counts.tsv')).read())
