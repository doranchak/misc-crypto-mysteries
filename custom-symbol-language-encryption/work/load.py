"""Shared loader: returns the final (corrected) reading as a list of lines of glyph ids."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
def load(merge_line1=True, keep_deleted=False):
    t = json.load(open(os.path.join(HERE, 'transcription.json')))
    out = []
    for nm in ['L1', 'L1c', 'L2', 'L3', 'L4', 'L5', 'L6']:
        toks = []
        for g, idx, flag in t['lines'][nm]:
            if flag == 'smudge': continue
            if flag == 'del' and not keep_deleted: continue
            if flag == 'ins' and keep_deleted: continue
            toks.append(g)
        out.append((nm, toks))
    if merge_line1:
        out = [('L1', out[0][1] + out[1][1])] + out[2:]
    return out
