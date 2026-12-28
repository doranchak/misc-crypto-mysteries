"""Transcription of the r/codes 1keyead image (u/Dapper-Cry6283, 2025-05-05).
Glyph ids are arbitrary ASCII names for the hand-drawn signs (see GLYPHS for what each looks like).
Read from the full-size i.redd.it/p74cen4bvuye1.jpeg (1160x804) with 2-3x zoomed crops."""
GLYPHS = {
 'a': ('α', 'alpha'),
 'T': ('ꞇ', 'tall stem with a short flag/bar on top (lines 1, 2, 5)'),
 'R': ('ɼ', 'tall stem with a hooked, arrow-like top bending right (lines 4, 6, 7, 9)'),
 'K': ('K', 'capital K'),
 'f': ('f', 'lower-case f'),
 'z': ('ꝛ', 'small 2/z-shaped hook (r rotunda-like)'),
 'c': ('c', 'round c'),
 'L': ('<', 'angular < (lines 2, 4)'),
 'J': ('⌋', 'flat foot stroke with a short up-tick at the right (like a turned r)'),
 'D': ('·', 'heavy dot at mid/base line, written as its own sign'),
 'S': ('Σ', 'capital sigma'),
 'm': ('μ', 'mu'),
 'p': ('π', 'pi'),
 'w': ('w', 'lower-case w'),
 'x': ('x', 'lower-case x'),
 'Y': ('ψ', 'psi'),
 'd': ('δ', 'delta'),
 'U': ('u̇', 'u with a dot above'),
 'B': ('β', 'beta'),
 'b': ('b', 'lower-case b'),
 'W': ('Ω', 'capital omega'),
 'I': ('Ɨ', 'serifed capital I with a cross-bar'),
 '3': ('ʒ', 'ezh-like hook with a long tail'),
 'g': ('γ', 'gamma'),
 'l': ('λ', 'lambda'),
 '9': ('ϑ', 'looped 9/theta-like sign joined to a small hook (one sign)'),
 'Q': ('Θ', 'capital theta, full cross-bar (line 5)'),
 's': ('ɵ', 'barred circle whose bar sticks out to the right (line 6)'),
 'q': ('⊖', 'circle with a short dash inside (line 7)'),
 'O': ('O', 'capital O'),
 'i': ('i', 'lower-case i'),
 'e': ('e', 'lower-case e'),
 'j': ('j', 'lower-case j'),
}
LINES = [
 'aTK fzKcJDS mzp mwx mYdS',
 'DULBWa xI xLK 3aTx',
 'xI gW xI lD x9YS',
 'lD mwJS 9YRLU',
 'g9QUJzJ J9QUJ BT 3i',
 'KORbaDKcxzJ sUJ RwfY',
 'BDx zRbqxzUaY le le',
 'mOUxYd xI BY jwJ',
 'fW lD fzKcJD fK9YRS',
]
def words():
    return [w for ln in LINES for w in ln.split()]
def pretty(s):
    return ''.join(GLYPHS[c][0] if c in GLYPHS else c for c in s)
if __name__ == '__main__':
    from collections import Counter
    for ln in LINES: print(pretty(ln))
    c = Counter(ch for ln in LINES for ch in ln if ch != ' ')
    print(len(c), 'glyph types,', sum(c.values()), 'glyphs,', len(words()), 'words')
    print(' '.join(f'{pretty(k)}:{v}' for k, v in c.most_common()))
