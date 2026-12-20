# Load labelled transcription: returns dict line -> list of atomic glyphs (merges '+', splits '|')
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def load(path=os.path.join(HERE, 'labels.txt'), keep_q=False):
    lines = {}
    for l in open(path, encoding='utf-8'):
        if l[:2].isdigit():
            k = int(l[:2]); toks = []
            for t in l[4:].split():
                if t == '+': continue
                for g in t.split('|'):
                    toks.append(g if keep_q else g.rstrip('?'))
            lines[k] = toks
    return lines
