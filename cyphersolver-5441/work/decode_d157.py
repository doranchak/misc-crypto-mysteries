#!/usr/bin/env python3
"""Independent re-decode of AHNOB SANTA CRUZ C.51 D.157 (cyphersolver no. 5441).

Written from scratch for this report (not a copy of Craig Vander Galien's code/decode.py).
Inputs (all CC BY 4.0, Craig Vander Galien, github.com/CraigVG/santa-cruz-1632-1634-ciphers):
  src/craigvg/repo/key1635/alphabet_syllables.tsv   sheet alphabet + syllabary + nulls
  src/craigvg/repo/key1635/nomenclator.tsv          sheet nomenclator (376 cells)
  src/craigvg/repo/5441/transcription.txt           D.157 frame 8 transcription
  src/craigvg/repo/5441/comparison/opus/transcription_opus.txt  blind second transcription
  src/craigvg/repo/5441/reading_es.md               their Spanish reading

Only the sheet itself is used for values (no per-letter key.json). Operators, from the sheet's
"Finales de vocales" and "Nulas" rows:  X^ = final vowel -> e,  X< = final vowel -> a,
X^I = group cancelled by a raised Roman I (null),  &edge / Ibar / Tedge = nulls.

Writes results/decode_d157.json and results/decode_d157.txt. Run: python3 -I work/decode_d157.py
"""
import json, os, re, sys, unicodedata

HERE = os.path.dirname(os.path.abspath(sys.argv[0]))
ROOT = os.path.dirname(HERE)
CV = os.path.join(ROOT, 'src', 'craigvg', 'repo')


def load_tsv(path):
    rows = []
    with open(path, encoding='utf-8') as f:
        head = f.readline().rstrip('\n').split('\t')
        for line in f:
            if not line.strip():
                continue
            parts = line.rstrip('\n').split('\t')
            rows.append(dict(zip(head, parts + [''] * (len(head) - len(parts)))))
    return rows


ALPHA = load_tsv(os.path.join(CV, 'key1635', 'alphabet_syllables.tsv'))
NOMEN = load_tsv(os.path.join(CV, 'key1635', 'nomenclator.tsv'))
KEY = {}
KIND = {}
for r in ALPHA:
    v = r['value']
    KEY[r['sign']] = '' if v == '∅' else v
    cell = r['cell']
    KIND[r['sign']] = 'null' if v == '∅' else ('letter' if cell.startswith('alphabet') else 'syllable')
for r in NOMEN:
    KEY[r['sign']] = r['value']
    KIND[r['sign']] = 'word'

VOWELS = 'aeiou'


def final_vowel(word, v):
    """Sheet operator: replace the final vowel of a code word by v."""
    if word and word[-1] in VOWELS:
        return word[:-1] + v
    return word + v


def value(tok):
    """Return (value, kind, note) for one transcription token."""
    if tok.endswith('^I'):
        return '', 'null', 'raised Roman I cancels the group'
    if tok in KEY:
        return KEY[tok], KIND[tok], ''
    if tok.endswith('^') and tok[:-1] in KEY:
        return final_vowel(KEY[tok[:-1]].lower(), 'e'), KIND[tok[:-1]], 'e-final operator'
    if tok.endswith('<') and tok[:-1] in KEY:
        return final_vowel(KEY[tok[:-1]].lower(), 'a'), KIND[tok[:-1]], 'a-final operator'
    return None, 'unknown', 'not a sheet cell'


def parse_transcription(path):
    lines = []
    with open(path, encoding='utf-8') as f:
        for raw in f:
            raw = raw.rstrip('\n')
            if not raw or raw.startswith('#'):
                continue
            label, body = raw.split('\t', 1) if '\t' in raw else raw.split(':', 1)
            body = body.strip()
            clear = re.findall(r'CLEAR\{(.*?)\}', body)
            toks = re.sub(r'CLEAR\{.*?\}', ' ', body).split()
            lines.append({'line': label.strip(), 'clear': clear, 'tokens': toks})
    return lines


def norm(s):
    s = unicodedata.normalize('NFD', s.lower().replace('ç', 'z'))
    s = ''.join(c for c in s if unicodedata.category(c) != 'Mn')
    s = s.replace('ç', 'z').replace('v', 'u')  # sheet V column = u/v; ç = z
    return re.sub(r'[^a-z?]', '', s)


def main():
    main_tr = parse_transcription(os.path.join(CV, '5441', 'transcription.txt'))
    opus_tr = parse_transcription(os.path.join(CV, '5441', 'comparison', 'opus', 'transcription_opus.txt'))

    out_lines = []
    stream = []
    n_cipher = n_null = n_unknown = 0
    used = {}
    for ln in main_tr:
        decoded = []
        for i, t in enumerate(ln['tokens'], 1):
            v, kind, note = value(t)
            if kind == 'null':
                n_null += 1
            elif v is None:
                n_unknown += 1
            else:
                n_cipher += 1
                used[t] = v
            decoded.append({'pos': f"{ln['line']}:{i}", 'tok': t, 'val': v, 'kind': kind, 'note': note})
            if v is None:
                stream.append('?')
            else:
                stream.append(v)
        out_lines.append({'line': ln['line'], 'clear': ln['clear'], 'groups': decoded})

    literal = ''.join(norm(s) if s != '?' else '?' for s in stream)

    # Their reading, cipher part only (drop the italic clear passages).
    reading = open(os.path.join(CV, '5441', 'reading_es.md'), encoding='utf-8').read()
    para = [p for p in reading.split('\n\n') if p.startswith('*El Rey')][0]
    cipher_part = re.sub(r'\*[^*]*\*', ' ', para)
    cipher_part = cipher_part.replace('[?reforçadas]', '?').replace('[?destas]', '?')
    target = norm(cipher_part)

    # Compare literal stream with the reading: a hole word in the reading ('?') may stand for any
    # run of decoded letters (the literal stream keeps one '?' per unknown sign).
    t_re = '^' + '[a-z?]+'.join(re.escape(p) for p in target.split('?')) + '$'
    m = re.match(t_re.replace('[a-z?]+', '([a-z?]+)'), literal)
    pieces_equal = m is not None
    holes = list(m.groups()) if m else []

    # Transcription agreement main vs Opus blind (line by line, position by position).
    agree = diff = 0
    diffs = []
    mlines = [l for l in main_tr if l['tokens']]
    for a, b in zip(mlines, opus_tr):
        ta, tb = a['tokens'], b['tokens']
        if len(ta) != len(tb):
            diffs.append((a['line'], 'length', len(ta), len(tb)))
        for j, (x, y) in enumerate(zip(ta, tb), 1):
            if x == y:
                agree += 1
            else:
                diff += 1
                diffs.append((a['line'], j, x, y))

    res = {
        'cipher_groups_valued': n_cipher,
        'null_groups': n_null,
        'unknown_groups': n_unknown,
        'total_groups': n_cipher + n_null + n_unknown,
        'distinct_signs_used': len(used),
        'literal_stream': literal,
        'reading_stream': target,
        'pieces_equal': pieces_equal,
        'hole_spans': holes,
        'transcription_agree': agree,
        'transcription_diff': diff,
        'transcription_diffs': diffs,
        'lines': out_lines,
        'used': used,
    }
    os.makedirs(os.path.join(ROOT, 'results'), exist_ok=True)
    with open(os.path.join(ROOT, 'results', 'decode_d157.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    with open(os.path.join(ROOT, 'results', 'decode_d157.txt'), 'w', encoding='utf-8') as f:
        for ln in out_lines:
            f.write(ln['line'] + '\t' + ' '.join(g['tok'] for g in ln['groups']) + '\n')
            f.write('\t' + ' | '.join('∅' if g['kind'] == 'null' else (g['val'] if g['val'] is not None else '[' + g['tok'] + ']') for g in ln['groups']) + '\n')
        f.write('\nliteral : ' + literal + '\nreading : ' + target + '\n')
    print('groups valued/null/unknown:', n_cipher, n_null, n_unknown)
    print('distinct signs used:', len(used))
    print('literal == reading outside the two holes:', pieces_equal, holes)
    print('main vs blind transcription: agree', agree, 'differ', diff)
    for d in diffs:
        print('  diff', d)


if __name__ == '__main__':
    main()
