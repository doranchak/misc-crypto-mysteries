"""Read work/trans.txt: one line per text row, words separated by '|',
glyphs written TL TR / BL BR (see build_report.py for the code legend).
'[X]' marks a crossed-out cell; it is dropped from the reading."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__))
def load(fn=os.path.join(HERE, 'trans.txt')):
    rows = []
    for line in open(fn):
        if line.startswith('#') or not line.strip(): continue
        r, rest = line.split(':', 1)
        rows.append([[g for g in w.split() if g != '[X]'] for w in rest.split('|')])
    return rows
def parts(g):
    return re.match(r'(.)(.)/(.)(.+)', g).groups()  # TL TR BL BR
