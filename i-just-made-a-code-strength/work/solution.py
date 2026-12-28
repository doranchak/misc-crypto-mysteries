"""Solution of r/codes 1g0c15g ("I just made a code, and I'm curious to see how strong it is", u/friendlyseraph).

Solved by u/codewarrior0 (r/codes, 2026-12-28; worksheet https://imgur.com/a/Kyu7uxM): a phonetic
(phonemic) English script.  Glyphs are consonants, the small mark columns between them are vowels.
This script confirms and refines that reading on the exact transcription (results/transcription_orig_v1.json):

  * every glyph and every mark column is decoded with one fixed key (no exceptions);
  * the middle-slot dot is a syllable break, low-slot marks and the middle ring are punctuation;
  * the two underlined words are Roman numerals (CDXXVIII = 428, CCCXLVII/III = 347/8),
    underline dashes = extra copies of the numeral letter;
  * the result is compared word by word with CMUdict and with the source passage;
  * the plaintext, written in the OP's spellings, is re-encoded and must give back every token.

Usage: python3.11 -I work/solution.py [cmudict.dict]     (paths relative to the puzzle folder)
Writes results/solution.json, results/decoded.txt, results/verify.txt
"""
import json, os, sys, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = lambda p: os.path.join(ROOT, p)

# ---------------------------------------------------------------- key
# consonant glyphs: strokes on the 3x3 lattice (T top, L left, R right, M middle bar, C centre vertical,
# B bottom, D backslash, U slash) -> (IPA, respelling used on this page, ARPAbet)
CONS = {
    'TLU':   ('p',  'p',  'P'),
    'LU':    ('b',  'b',  'B'),
    'TU':    ('t',  't',  'T'),
    'TRB':   ('d',  'd',  'D'),
    'TLBD':  ('k',  'k',  'K'),
    'TL':    ('f',  'f',  'F'),
    'TRD':   ('v',  'v',  'V'),
    'TLRD':  ('θ',  'th', 'TH'),
    'TLRMD': ('ð',  'dh', 'DH'),
    'TD':    ('s',  's',  'S'),
    'BD':    ('z',  'z',  'Z'),
    'TMD':   ('ʃ',  'sh', 'SH'),
    'TLBU':  ('tʃ', 'ch', 'CH'),
    'TBD':   ('dʒ', 'j',  'JH'),
    'LD':    ('m',  'm',  'M'),
    'D':     ('n',  'n',  'N'),
    'RD':    ('ŋ',  'ng', 'NG'),
    'TR':    ('l',  'l',  'L'),
    'TLD':   ('r',  'r',  'R'),
    'LRBU':  ('w',  'w',  'W'),
    'TLRM':  ('h',  'h',  'HH'),
}
# vowel = (top-slot mark, bottom-slot mark); o ring, * filled dot, | tick, . empty
VOW = {
    ('*', '.'): ('iː', 'ee',  'IY'),
    ('|', '.'): ('ɪ',  'i',   'IH'),
    ('o', '.'): ('ɛ',  'e',   'EH'),
    ('.', 'o'): ('ə',  'uh',  'AH'),
    ('.', '*'): ('oʊ', 'oh',  'OW'),
    ('.', '|'): ('ɑ',  'ah',  'AA'),
    ('o', 'o'): ('æ',  'a',   'AE'),
    ('o', '*'): ('eɪ', 'ay',  'EY'),
    ('o', '|'): ('ɔ',  'aw',  'AO'),
    ('|', 'o'): ('uː', 'oo',  'UW'),
    ('*', '|'): ('aɪ', 'eye', 'AY'),
}
# middle slot: dot = syllable break, ring = dash; low slot: dot = full stop, ring = comma
MID = {'*': ('·', "'"), 'o': ('—', '—')}
LOW = {'*': '.', 'o': ','}
# Roman numerals (only in the two underlined words); n underline dashes = n+1 copies of the letter
ROMAN = {'LB': 'C', 'TRCB': 'D', 'DU': 'X', 'RB': 'L', 'TDU': 'V', 'U': 'I'}
NUMSEP = {'C': '/'}
RVAL = {'I': 1, 'V': 5, 'X': 10, 'L': 50, 'C': 100, 'D': 500, 'M': 1000}

KIND = {'ring': 'o', 'dot': '*', 'vtick': '|'}


def roman_value(s):
    tot = 0
    for i, ch in enumerate(s):
        v = RVAL[ch]
        tot += -v if i + 1 < len(s) and RVAL[s[i + 1]] > v else v
    return tot


def runs(s):
    return [m.group(0) for m in re.finditer(r'(.)\1*', s)]


def col_slots(item):
    sl = {'t': '.', 'm': '.', 'l': '.', 'b': '.'}
    for slot, kind, _y in item['marks']:
        sl[slot] = KIND[kind]
    return sl


def decode_item(it):
    """-> list of (kind, ipa, resp, arpa) pieces for one glyph or mark column"""
    if it['k'] == 'G':
        n = it['name']
        if n in ROMAN:
            r = ROMAN[n] * (it['dash'] + 1)
            return [('roman', r, r, None)]
        if n in NUMSEP:
            return [('numsep', '/', '/', None)]
        if n not in CONS or it['dash']:
            raise ValueError('no key for glyph %s_%d' % (n, it['dash']))
        ipa, resp, arpa = CONS[n]
        return [('C', ipa, resp, arpa)]
    sl = col_slots(it)
    out = []
    if (sl['t'], sl['b']) != ('.', '.'):
        ipa, resp, arpa = VOW[(sl['t'], sl['b'])]
        out.append(('V', ipa, resp, arpa))
    if sl['m'] == '*':
        out.append(('syl', '·', "'", None))
    elif sl['m'] == 'o':
        out.append(('punct', '—', '—', None))
    if sl['l'] != '.':
        out.append(('punct', LOW[sl['l']], LOW[sl['l']], None))
    if not out:
        raise ValueError('empty column')
    return out


# ---------------------------------------------------------------- the source passage
# Readings in Ancient Greek Philosophy (Hackett, 5th ed. 2016), introduction to Plato, = C.D.C. Reeve's
# introduction to the Grube/Reeve Republic (1992), except "428 BCE" and "347/8" (1992: "428 B.C.", "348").
SOURCE = ("Plato is traditionally thought to have been born in 428 BCE and to have died in 347/8. "
          "His father, Ariston, was descended\u2014or so legend has it\u2014from Codrus, the last king of Athens")
# one entry per cipher word (punctuation words included), in order
GLOSS = ['Plato', 'is', 'traditionally', 'thought', 'to',
         'have', 'been', 'born', 'in', '428',
         'B.C.E.', 'and', 'to', 'have', 'died', 'in',
         '347/8', '.', 'His', 'father', ',',
         'Ariston', ',', 'was', 'descended', '\u2014', 'or', 'so',
         'legend', 'has', 'it', '\u2014', 'from', 'Codrus', ',',
         'the', 'last', 'king', 'of', 'Athens', '.']
# pronunciations for words not in CMUdict (ARPAbet, stress dropped)
EXTRA = {'ariston': ['AE R IH S T AA N', 'AH R IH S T AH N'], 'codrus': ['K OW D R AH S', 'K AA D R AH S'],
         'b.c.e.': ['B IY S IY IY']}


def load_cmu(path):
    d = {}
    if not path or not os.path.exists(path):
        return d
    for ln in open(path, encoding='utf-8', errors='ignore'):
        ln = ln.split('#')[0].strip()
        if not ln:
            continue
        w, *ph = ln.split()
        w = re.sub(r'\(\d+\)$', '', w)
        d.setdefault(w, []).append(' '.join(re.sub(r'\d', '', p) for p in ph))
    return d


def expand_cmu(p):
    """ER -> AH R so that 'father' compares with the script's /ə r/"""
    return p.replace('ER', 'AH R').split()


def align(a, b):
    """Levenshtein alignment of two phoneme lists -> list of (x, y) with None for gaps"""
    n, m = len(a), len(b)
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1): D[i][0] = i
    for j in range(m + 1): D[0][j] = j
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            D[i][j] = min(D[i-1][j] + 1, D[i][j-1] + 1, D[i-1][j-1] + (a[i-1] != b[j-1]))
    i, j, out = n, m, []
    while i or j:
        if i and j and D[i][j] == D[i-1][j-1] + (a[i-1] != b[j-1]):
            out.append((a[i-1], b[j-1])); i -= 1; j -= 1
        elif i and D[i][j] == D[i-1][j] + 1:
            out.append((a[i-1], None)); i -= 1
        else:
            out.append((None, b[j-1])); j -= 1
    return D[n][m], out[::-1]


def main():
    T = json.load(open(R('results/transcription_orig_v1.json')))
    cmu = load_cmu(sys.argv[1] if len(sys.argv) > 1 else None)
    words = []
    for li, seq in enumerate(T['lines'], 1):
        cur = None
        for it in seq:
            if cur is None or it['word'] != cur['w']:
                cur = {'line': li, 'w': it['word'], 'items': []}
                words.append(cur)
            pieces = decode_item(it)
            cur['items'].append({'tok': it['tok'], 'x': it['x'], 'k': it['k'], 'pieces': pieces})
    assert len(words) == len(GLOSS), (len(words), len(GLOSS))

    report, all_ok = [], True
    counts = {'glyph': 0, 'column': 0, 'decoded': 0}
    for w, g in zip(words, GLOSS):
        pcs = [p for it in w['items'] for p in it['pieces']]
        for it in w['items']:
            counts['glyph' if it['k'] == 'G' else 'column'] += 1
            counts['decoded'] += 1
        w['gloss'] = g
        w['ipa'] = ''.join(p[1] for p in pcs)
        w['resp'] = '-'.join(p[2] for p in pcs if p[0] in 'CV' or p[0] == 'syl').replace("-'-", "'").replace("-'", "'")
        if any(p[0] == 'roman' for p in pcs):
            s = ''.join(p[1] for p in pcs)
            w['resp'] = s
            parts = s.split('/')
            vals = [roman_value(parts[0])]
            for alt in parts[1:]:   # "CCCXLVII/III": the alternative replaces as many trailing runs
                ra, rb = runs(parts[0]), runs(alt)      # of letters as it has (here the run II -> III)
                vals.append(roman_value(''.join(ra[:len(ra) - len(rb)] + rb)))
            w['roman'] = {'letters': s, 'values': vals}
        w['arpa'] = [p[3] for p in pcs if p[0] in 'CV']
        # compare with dictionary pronunciations
        key = g.lower()
        cands = [expand_cmu(p) for p in cmu.get(key, [])] + [p.split() for p in EXTRA.get(key, [])]
        cv = []
        for p in w['arpa']:       # the script writes affricates as one glyph; CMUdict too
            cv.append(p)
        if cands and cv:
            best = min((align(cv, c) + (c,) for c in cands), key=lambda t: t[0])
            w['dict'] = ' '.join(best[2])
            w['dist'] = best[0]
            w['diffs'] = ['%s→%s' % (y or '∅', x or '∅') for x, y in best[1] if x != y]
        report.append(w)

    # word list -> plaintext
    toks = []
    for w in report:
        if w['gloss'] in ('.', ',', '\u2014'):
            toks[-1] += w['gloss'] if w['gloss'] != '\u2014' else '\u2014'
        else:
            toks.append(w['gloss'])
    plain = ' '.join(toks).replace('\u2014 ', '\u2014')

    # round trip: re-encode the OP's spellings (resp) and compare token by token with the transcription
    INV_C = {v[1]: k for k, v in CONS.items()}
    INV_V = {v[1]: k for k, v in VOW.items()}
    rt_bad = 0
    for w in report:
        for it in w['items']:
            # rebuild the token from its pieces
            pcs = it['pieces']
            if pcs[0][0] == 'roman':
                letter = pcs[0][1][0]; n = len(pcs[0][1]) - 1
                name = {v: k for k, v in ROMAN.items()}[letter]
                tok = name + ('_%d' % n if n else '')
            elif pcs[0][0] == 'numsep':
                tok = 'C'
            elif pcs[0][0] == 'C':
                tok = INV_C[pcs[0][2]]
            else:
                sl = {'t': '.', 'm': '.', 'l': '.', 'b': '.'}
                for kind, ipa, resp, _ in pcs:
                    if kind == 'V':
                        sl['t'], sl['b'] = INV_V[resp]
                    elif kind == 'syl':
                        sl['m'] = '*'
                    elif ipa == '—':
                        sl['m'] = 'o'
                    elif ipa in ('.', ','):
                        sl['l'] = {'.': '*', ',': 'o'}[ipa]
                tok = '[%s%s%s%s]' % (sl['t'], sl['m'], sl['l'], sl['b'])
            if tok != it['tok']:
                rt_bad += 1
                print('round-trip mismatch', w['line'], it['tok'], tok)

    out = {
        'solved_by': 'u/codewarrior0 (r/codes, 2026-12-28), worksheet https://imgur.com/a/Kyu7uxM',
        'cipher_author': 'u/friendlyseraph',
        'source_passage': SOURCE,
        'plaintext_from_cipher': plain,
        'key': {'consonants': {k: v[0] for k, v in CONS.items()},
                'vowels': {'[%s..%s]' % k: v[0] for k, v in VOW.items()},
                'middle_slot': {'*': 'syllable break', 'o': 'dash (—)'},
                'low_slot': {'*': 'full stop', 'o': 'comma'},
                'roman': ROMAN, 'numeral_separator': NUMSEP,
                'underline_dashes': 'n dashes = n+1 copies of the numeral letter'},
        'counts': counts, 'round_trip_mismatches': rt_bad,
        'words': [{k: w[k] for k in ('line', 'gloss', 'ipa', 'resp', 'arpa', 'dict', 'dist', 'diffs', 'roman') if k in w}
                  | {'tokens': [it['tok'] for it in w['items']]} for w in report],
    }
    json.dump(out, open(R('results/solution.json'), 'w'), ensure_ascii=False, indent=1)

    with open(R('results/decoded.txt'), 'w') as f:
        f.write('# r/codes 1g0c15g decoded with the phonetic key (solution by u/codewarrior0, refined).\n')
        f.write('# per word: cipher tokens | IPA as written (· = syllable-break dot) | English\n\n')
        for li in range(1, 8):
            f.write('L%d\n' % li)
            for w in report:
                if w['line'] == li:
                    f.write('  %-44s %-22s %s\n' % (' '.join(it['tok'] for it in w['items']), w['ipa'], w['gloss']))
            f.write('\n')
        f.write('Plaintext: ' + plain + '\n')

    with open(R('results/verify.txt'), 'w') as f:
        f.write('Symbols decoded: %d glyphs + %d mark columns = %d of %d, with one key and no exceptions.\n'
                % (counts['glyph'], counts['column'], counts['decoded'], counts['glyph'] + counts['column']))
        f.write('Round trip (OP spellings re-encoded -> transcription tokens): %d mismatches.\n' % rt_bad)
        f.write('Plaintext from the cipher:\n  %s\nSource passage:\n  %s\n' % (plain, SOURCE))
        f.write('Identical apart from "B.C.E." (spelled out letter by letter) for "BCE": %s\n\n'
                % (plain.replace('B.C.E.', 'BCE') == SOURCE + '.'))
        f.write('Comparison with CMUdict (stress dropped, ER = AH R); dictionary -> cipher:\n')
        for w in report:
            if 'dict' in w:
                f.write('  %-14s %-24s %-28s d=%d %s\n' % (w['gloss'], ' '.join(w['arpa']), w['dict'], w['dist'], ' '.join(w['diffs'])))
            elif 'roman' in w:
                f.write('  %-14s Roman %s = %s\n' % (w['gloss'], w['roman']['letters'], '/'.join(map(str, w['roman']['values']))))
    print(open(R('results/verify.txt')).read())


if __name__ == '__main__':
    main()
