#!/usr/bin/env python3
"""OP's reply to the solve (r/ciphers 1ywcmmr, u/hello14386):
    zlkdoxqwodwlrqv, qbiib elkhpqvle, afx vbr cxii clp fqr?
Letter-by-letter alignment against the reading
    congratulations, tell (m)e honest(ly), did you fall for it?
Each cipher letter is classed by the shift that turns the plaintext letter into it.
Writes ../followup.txt and work/followup.json (used by the report)."""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CT = 'zlkdoxqwodwlrqv, qbiib elkhpqvle, afx vbr cxii clp fqr?'
# reading aligned to the cipher words ('' = no plaintext letter, '-' = dropped letter noted separately)
READ = [('zlkdoxqwodwlrqv', 'congratulations'),
        ('qbiib', 'telle'),            # "tell me" with the m left out
        ('elkhpqvle', 'honest???'),    # "honestly": last three cipher letters garbled
        ('afx', 'did'), ('vbr', 'you'), ('cxii', 'fall'), ('clp', 'for'), ('fqr', 'it?')]


def sh(c, p):
    d = (ord(c) - ord(p)) % 26
    return d - 26 if d > 13 else d


rows = []
for cw, pw in READ:
    for c, p in zip(cw, pw):
        dm3 = chr((ord(c) - 97 + 3) % 26 + 97)   # undo -3
        dp3 = chr((ord(c) - 97 - 3) % 26 + 97)   # undo +3
        if p == '?':
            s, cls = None, 'unclear'
        else:
            s = sh(c, p)
            cls = 'minus3' if s == -3 else 'plus3' if s == 3 else 'slip'
        rows.append({'c': c, 'm3': dm3, 'p3': dp3, 'p': p, 'shift': s, 'cls': cls, 'word': cw})
counts = {}
for r in rows:
    counts[r['cls']] = counts.get(r['cls'], 0) + 1
minus3 = ' '.join(''.join(chr((ord(c) - 97 + 3) % 26 + 97) for c in w) for w, _ in READ)
plus3 = ' '.join(''.join(chr((ord(c) - 97 - 3) % 26 + 97) for c in w) for w, _ in READ)
out = ['OP reply cipher (follow-up), aligned letter by letter',
       'cipher:          ' + CT,
       'undo -3 (ROT+3): ' + minus3,
       'undo +3 (ROT-3): ' + plus3,
       'reading:         congratulations, tell me honestly, did you fall for it?',
       '',
       ' # c  undo-3 undo+3 plain shift class']
for i, r in enumerate(rows, 1):
    shift = '' if r['shift'] is None else '%+d' % r['shift']
    out.append(f"{i:2d} {r['c']}  {r['m3']}      {r['p3']}      {r['p']}     {shift:>4} {r['cls']}")
out.append('')
out.append('counts: ' + ', '.join(f'{k}={v}' for k, v in sorted(counts.items())))
out.append("also: 'm' of 'me' has no cipher letter; 'ly' of 'honestly' appears as 'vle'; 'fqr' has one letter more than 'it'")
open(os.path.join(ROOT, 'followup.txt'), 'w', encoding='utf-8').write('\n'.join(out) + '\n')
json.dump({'ct': CT, 'rows': rows, 'minus3': minus3, 'plus3': plus3, 'counts': counts},
          open(os.path.join(HERE, 'followup.json'), 'w', encoding='utf-8'), ensure_ascii=False)
print('\n'.join(out))
