"""Decode results/p24_transcription.txt with the p. 83 key, draw the cipher signs, and count them.

The transcription already writes each sign as its key value, so 'decoding' strips the notation; the script also
renders every sign as a box-drawing shape (the cipher as it looks) so the reading can be checked against the image.
usage: python3.11 -I work/decode_p24.py results/p24_transcription.txt results/
"""
import os, re, sys

# p. 83 "Die Figur unserer geheimen Schrift": shape of the cell walls; the second letter of a cell has a dot
SHAPE = {'a': '┘', 'b': '┘·', 'c': '⊔', 'd': '⊔·', 'e': '└', 'f': '└·', 'g': '⊐', 'h': '⊐·', 'i': '□', 'k': '□·',
         'l': '⊏', 'm': '⊏·', 'n': '┐', 'o': '┐·', 'p': '⊓', 'q': '⊓·', 'r': '┌', 's': '┌·', 't': 'V', 'u': 'V·',
         'v': '>', 'w': '>·', 'y': '<·', 'x': 'Λ·', 'z': 'Λ'}
LIG = {'ae': '⊥', 'oe': 'ㄣ', 'ue': '▽·', 'ch': '□ꜛ', 'ck': '⧈', 'sch': '┌·ꜛ', 'ss': '┌·^', 'st': '┌·ˇ',
       'th': 'Vꜛ', 'und': 'V·ꝺ', 'lich': '⊏g', 'tz': 'A'}
DOUBLE = {'ll', 'nn', 'tt', 'ff', 'mm', 'rr', 'ss2'}
TOK = re.compile(r'\[(\w+)\]|\(([^)]*)\)|\{([^}]*)\}|([a-z])|([ =,;.:])')


def parse(line):
    for m in TOK.finditer(line):
        lig, clear, hidden, ch, punct = m.groups()
        if lig:
            yield ('dbl' if lig in DOUBLE else 'lig', lig)
        elif clear is not None:
            yield ('clear', clear)
        elif hidden is not None:
            yield ('hidden', hidden)
        elif ch:
            yield ('sign', ch)
        else:
            yield ('punct', punct)


def main(src, outdir):
    lines = [l.rstrip('\n') for l in open(src, encoding='utf-8') if re.match(r'^\d\d ', l)]
    plain, shapes = [], []
    n_sign = n_lig = n_dbl = n_clear = n_hidden = 0
    for l in lines:
        num, body = l[:2], l[3:]
        p, s = [], []
        for kind, v in parse(body):
            if kind == 'sign':
                p.append(v); s.append(SHAPE[v]); n_sign += 1
            elif kind == 'lig':
                p.append({'ae': 'ä', 'oe': 'ö', 'ue': 'ü'}.get(v, v)); s.append('[' + LIG[v] + ']'); n_lig += 1
            elif kind == 'dbl':
                p.append(v); s.append(SHAPE[v[0]] + '″'); n_dbl += 1
            elif kind == 'clear':
                p.append(v); s.append('(' + v + ')'); n_clear += 1
            elif kind == 'hidden':
                p.append('[' + v + ']'); s.append('{gutter}'); n_hidden += 1
            else:
                p.append(v); s.append(' ' if v == ' ' else v)
        plain.append(num + ' ' + ''.join(p))
        shapes.append(num + ' ' + ' '.join(x for x in ''.join(
            (t if t == ' ' else t + ' ') for t in s).split(' ') if x))
    with open(os.path.join(outdir, 'p24_decoded_lines.txt'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(plain) + '\n')
    with open(os.path.join(outdir, 'p24_cipher_shapes.txt'), 'w', encoding='utf-8') as f:
        f.write('# p. 24 cipher drawn with box-drawing approximations of the signs (see the key table)\n')
        f.write('\n'.join(shapes) + '\n')
    print('lines', len(lines), 'single signs', n_sign, 'ligature signs', n_lig, 'doubled signs', n_dbl,
          'clear items', n_clear, 'gutter gaps', n_hidden, 'total cipher signs', n_sign + n_lig + n_dbl)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
