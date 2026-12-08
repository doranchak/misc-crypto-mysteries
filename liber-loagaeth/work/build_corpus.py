#!/usr/bin/env python3
"""Build the analysis corpus for Liber Loagaeth from Peterson's HTML + the parsed tables.

Usage: python3 build_corpus.py <sl3189.htm> <data/peterson_parsed.json> <out data/loagaeth_corpus.json>

Output JSON:
  leaves: [{id, folio, layout ('grid'|'series'|'diagonal'), title, rows:[str], text:str,
            grid: 49 strings of 49 chars ('.' = empty cell), orient: 49 strings or None,
            ins: count of excluded insertion cells, irregular: [[row,len],...], dots: word-split rows}]
  leaf1_words: words of leaf 1a/1b (Sl. 3188 + Sl. 3189 ff. 1-9), syllable-joined
  leaf1_text: same as running text
  glosses: the meanings recorded in the manuscript notes
Letters are lowercased; accents dropped; j->i is NOT applied here (done in analysis when needed).
Cells marked as coloured/bold insertions by Peterson (capital words, number blocks) are kept in
the grid but excluded from `text`.
"""
import html
import json
import re
import sys

ACC = str.maketrans({"á": "a", "é": "e", "í": "i", "ó": "o", "ú": "u", "ý": "y",
                     "à": "a", "ÿ": "y", "ä": "a", "ë": "e", "ö": "o", "ü": "u",
                     "â": "a", "ê": "e", "î": "i", "ô": "o", "û": "u", "ā": "a",
                     "õ": "o", "ã": "a"})

GLOSSES = [
    ("Loagaeth / Logah", "Speech from God", "Sl. 3188, 18 June 1583 (title of the book)"),
    ("gohed (pronounced iohed)", "One everlasting, and all things descending upon one", "leaf 1a row 10, note 18"),
    ("gohed ascha", "One God", "leaf 1a row 10, note 18"),
    ("canse", "mighty", "leaf 1a row 10, note 19"),
    ("crusecanse", "more mighty", "leaf 1a row 10, note 19"),
    ("pola", "two together", "leaf 1a row 11, note 23"),
    ("pala", "two separated", "leaf 1a row 11, note 23"),
]


def leaf1(s):
    a = s.find('<H3 id=l1a>')
    b = s.find('<H2 id=l2a>')
    sec = s[a:b]
    sec = re.sub(r'<TD CLASS=NOTE>.*?(?=</TR>|<TR>)', ' ', sec, flags=re.S | re.I)
    sec = re.sub(r'<PRE.*?</PRE>', ' ', sec, flags=re.S | re.I)
    sec = re.sub(r'<!--.*?-->', ' ', sec, flags=re.S)
    sec = re.sub(r'<SUP>.*?</SUP>', ' ', sec, flags=re.S | re.I)
    sec = re.sub(r'<(s|STRIKE)>.*?</\1>', ' ', sec, flags=re.S | re.I)  # struck-out words
    sec = re.sub(r'<em class=pg[^>]*>.*?</em>', ' ', sec, flags=re.S | re.I)

    def joinu(m):
        t = html.unescape(m.group(1))
        return re.sub(r'[\s \-]+', '', t)
    sec = re.sub(r'<U>(.*?)</U>', joinu, sec, flags=re.S | re.I)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', sec))
    t = re.sub(r'\[[^\]]*\]', ' ', t)          # [LEAF 1a], [*1.], [4r]
    t = re.sub(r'\b\d+\s*\.', ' ', t)          # row numbers
    t = t.replace('{', '').replace('}', '')
    t = re.sub(r'(\w)-(\w)', r'\1\2', t)       # syllable hyphens
    t = re.sub(r'(\w)-(\w)', r'\1\2', t)
    import unicodedata
    t = unicodedata.normalize('NFC', t)
    t = ''.join(ch for ch in unicodedata.normalize('NFD', t) if unicodedata.category(ch) != 'Mn')
    t = t.translate(ACC).lower()
    words = re.findall(r'[a-z]+', t)
    return words


def folio_of(s):
    """Map leaf id -> folio marker that precedes it (Peterson's [10v] style markers)."""
    out = {}
    pat = re.compile(r'<em class=pg id=f?(\w+)>|<H\d id=(l\d+[ab])>|<A NAME="(l\d+[ab])">', re.I)
    cur = None
    for m in pat.finditer(s):
        if m.group(1):
            cur = m.group(1)
        else:
            out[m.group(2) or m.group(3)] = cur
    return out


def diag_positions(side_len_pattern):
    """Return list of (r,c) 0-based in Peterson's reading order for a diamond leaf.
    Lines of the 'a'-type (lengths 2,4,..48,48,..,2) are anti-diagonals r+c = 2k+1 (1-based),
    lines of the 'b'-type (1,3,...,49,...,1) are r+c = 2k. Each line starts in the left column
    (or the bottom row) and climbs up to the right."""
    pass


def build(src_html, parsed_json):
    s = open(src_html, encoding='latin-1').read().replace('\r\n', '\n')
    parsed = json.load(open(parsed_json))
    fol = folio_of(s)
    leaves = []
    for rec in parsed:
        lid = rec['id']
        if not re.fullmatch(r'l\d+[ab]', lid) or lid in ('l1a', 'l1b'):
            continue
        rows = rec['rows']
        layout = rec['format']
        title = re.sub(r'\[.*?\]', '', rec.get('title', '')).strip()
        title = re.sub(r'^These letters.*', 'Necprilga lvpvarn', title)
        grid = [['.'] * 49 for _ in range(49)]
        orient = [[' '] * 49 for _ in range(49)] if layout == 'series' else None
        text_parts = []
        rowstrs = []
        irregular = []
        ins = 0
        dots = []
        if layout in ('grid', 'series'):
            for r, cells in enumerate(rows):
                if len(cells) != 49:
                    irregular.append([r + 1, len(cells)])
                rs = ''
                for c, cell in enumerate(cells):
                    ch = cell['ch']
                    if c < 49 and r < 49:
                        grid[r][c] = ch
                        if orient is not None:
                            orient[r][c] = cell['ori'] or 'u'
                    if cell['ins'] or not ch.isalpha():
                        ins += 1
                        continue
                    rs += ch.lower()
                rowstrs.append(rs)
                text_parts.append(rs)
                st = set(rec['starts'][r])
                if st:
                    w = ''.join(('|' if i in st else '') + (c2['ch'].lower()) for i, c2 in enumerate(cells))
                    dots.append(w)
        else:  # diagonal
            nlines = len(rows)
            lens = [len(x) for x in rows]
            atype = lens[0] % 2 == 0  # first line has 2 cells -> odd anti-diagonals
            for k, cells in enumerate(rows):
                s_ = (2 * (k + 1) + 1) if atype else (2 * (k + 1))   # 1-based r+c
                # cells of anti-diagonal r+c = s_, from bottom-left upwards
                rr0 = min(s_ - 1, 49)
                pos = [(rr, s_ - rr) for rr in range(rr0, 0, -1) if 1 <= s_ - rr <= 49]
                if len(pos) != len(cells):
                    irregular.append([k + 1, len(cells), len(pos)])
                rs = ''
                for i, cell in enumerate(cells):
                    ch = cell['ch']
                    if i < len(pos):
                        r1, c1 = pos[i]
                        grid[r1 - 1][c1 - 1] = ch
                    if cell['ins'] or not ch.isalpha():
                        ins += 1
                        continue
                    rs += ch.lower()
                rowstrs.append(rs)
                text_parts.append(rs)
        leaves.append({
            'id': lid, 'folio': ('%d%s' % (int(lid[1:-1]) + 8, 'r' if lid[-1] == 'a' else 'v')),
            'layout': layout, 'title': title,
            'rows': rowstrs, 'text': ''.join(text_parts),
            'grid': [''.join(g) for g in grid],
            'orient': [''.join(o) for o in orient] if orient else None,
            'ins': ins, 'irregular': irregular, 'dots': dots,
        })
    # leaf 1b single-letter rows (41-49) are in parsed l1b
    l1b = [r for r in parsed if r['id'] == 'l1b'][0]
    l1b_rows = [''.join(c['ch'].lower() for c in row if c['ch'].isalpha()) for row in l1b['rows']]
    words = leaf1(s)
    return {
        'source': 'Joseph H. Peterson, Liber Loagaeth (esotericarchives.com/dee/sl3189.htm), transcription of BL Sloane MS 3189 (+Sl. 3188 for leaf 1)',
        'leaves': leaves,
        'leaf1_words': words,
        'leaf1b_letter_rows': l1b_rows,
        'glosses': GLOSSES,
    }


if __name__ == '__main__':
    out = build(sys.argv[1], sys.argv[2])
    json.dump(out, open(sys.argv[3], 'w'))
    L = out['leaves']
    print('leaves', len(L), 'letters', sum(len(x['text']) for x in L), 'leaf1 words', len(out['leaf1_words']))
    for x in L:
        print(x['id'], x['folio'], x['layout'], len(x['text']), 'ins', x['ins'], 'irr', x['irregular'][:4], 'dots', len(x['dots']), '|', x['title'])
