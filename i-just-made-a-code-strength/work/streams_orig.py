"""Symbol streams from the original-image transcription (results/orig_words.json).
Low-slot marks ([..*.] filled, [..o.] ring) are treated as punctuation: they end a word (in line 3 word 1
they split the word into abbreviation-like pieces).  Modes:
  A  glyphs (incl. underline count) and whole mark columns are separate symbols
  B  glyphs only (marks and underlines dropped)
  Bd glyphs only, underline counts kept
  C  each mark column fused onto the preceding glyph of the same word (word-initial columns stand alone)
  P  each mark column fused onto the following glyph of the same word (word-final columns stand alone)
  E  every single mark is a symbol (slot+type, top-to-bottom within a column)
"""
import json, sys
PUNCT = ('[..*.]', '[..o.]')
def load(path=None):
    import os
    path = path or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'results/orig_words.json')
    return json.load(open(path))
def pieces(L):
    """split words at punctuation marks; returns list of word token lists (punctuation removed)"""
    out = []
    for line in L:
        for w in line:
            cur = []
            for t in w:
                if t in PUNCT:
                    if cur: out.append(cur)
                    cur = []
                else: cur.append(t)
            if cur: out.append(cur)
    return out
def words(L, mode):
    W = pieces(L); out = []
    for w in W:
        if mode == 'A': out.append(list(w))
        elif mode == 'B':
            x = [t.split('_')[0] for t in w if not t.startswith('[')]
            if x: out.append(x)
        elif mode == 'Bd':
            x = [t for t in w if not t.startswith('[')]
            if x: out.append(x)
        elif mode == 'C':
            x = []
            for t in w:
                if t.startswith('[') and x and not x[-1].startswith('['): x[-1] = x[-1] + t
                else: x.append(t)
            out.append(x)
        elif mode == 'P':
            x = []; pend = ''
            for t in w:
                if t.startswith('['): pend += t
                else: x.append(pend + t); pend = ''
            if pend: x.append(pend)
            out.append(x)
        elif mode in ('As', 'At', 'Ax'):
            x = []
            for t in w:
                if t.startswith('['):
                    if mode == 'As': x.append('[' + ''.join(c if ch != '.' else '.' for c, ch in zip('tmlb', t[1:5])) + ']')
                    elif mode == 'At': x.append('[' + ''.join(sorted(ch for ch in t[1:5] if ch != '.')) + ']')
                    else: x.append('[V]')
                else: x.append(t)
            out.append(x)
        elif mode in ('Eb', 'En'):   # E with bottom-to-top order inside a column; En: E without the dash words
            x = []
            if mode == 'En' and any('_' in t for t in w): continue
            for t in w:
                if t.startswith('['):
                    sl = list(zip('tmlb', t[1:5]))
                    if mode == 'Eb': sl = sl[::-1]
                    for s, ch in sl:
                        if ch != '.': x.append(s + ch)
                else: x.append(t)
            out.append(x)
        elif mode == 'An':
            if any('_' in t for t in w): continue
            out.append(list(w))
        elif mode == 'E':
            x = []
            for t in w:
                if t.startswith('['):
                    for s, ch in zip('tmlb', t[1:5]):
                        if ch != '.': x.append(s + ch)
                else: x.append(t)
            out.append(x)
    return out
if __name__ == '__main__':
    import collections
    L = load(sys.argv[1] if len(sys.argv) > 1 else None)
    for m in ('A', 'An', 'As', 'At', 'B', 'Bd', 'C', 'P', 'E', 'Eb', 'En'):
        W = words(L, m); c = collections.Counter(s for w in W for s in w); N = sum(c.values())
        ic = sum(v * (v - 1) for v in c.values()) / (N * (N - 1))
        print(f"{m}: {len(W)} words, {N} symbols, {len(c)} types, IC {ic:.4f}, 1-sym words {sum(len(w)==1 for w in W)}, lengths {[len(w) for w in W]}")
