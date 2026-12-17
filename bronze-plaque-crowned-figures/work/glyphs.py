"""Glyph-by-glyph transcription of the plaque (Barnes Foundation A206).

Boxes are in pixel coordinates of the Reddit photo src/5867cao4m1a11.jpg (3024x4032).
They were placed by hand from enlarged crops with pixel rulers (work/ruler.py) and checked
against the sharper Barnes Foundation photo (boxes mapped through the SIFT homography in
results/homography.json).

Each glyph has a TYPE (its letter form, written with the closest Unicode character) and a
certainty: 'sure', 'likely' or 'doubtful'.

Running this file writes src/transcription.json and src/transcription.txt.
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---------------------------------------------------------------------------------------
# Letter forms. 'lm' gives the letters each form may stand for when the text is tried as
# Latin (lat), Greek (grc) or Cyrillic (cyr) writing. The lists are deliberately generous:
# they include mirrored and turned readings, so a hidden text gets every chance to show.
# ---------------------------------------------------------------------------------------
TYPES = {
 'И': dict(name='backward N', shape='N with its diagonal running bottom-left to top-right',
           lat='N written backward', grc='Ν (nu) backward', cyr='И (i)', flip='mirror of N',
           lm=dict(lat=['n'], grc=['ν'], cyr=['и', 'н'])),
 '∀': dict(name='A turned upside down', shape='the plaque\'s own A form (flat bar over the apex, low crossbar, flared feet) rotated 180°: horns on top, bar near the top, flat bar at the bottom',
           lat='A upside down; or V / Y as it stands', grc='Α upside down; Υ as it stands', cyr='А upside down; У as it stands',
           flip='turned A', lm=dict(lat=['a', 'v', 'y'], grc=['α', 'υ'], cyr=['а', 'у'])),
 'Б': dict(name='6-shape', shape='bar on top, closed bowl below (like Cyrillic Б or a 6)',
           lat='b, G?', grc='δ (small delta), ϐ (curly beta)', cyr='Б (b)', flip='-',
           lm=dict(lat=['b', 'g'], grc=['δ', 'β'], cyr=['б'])),
 'O': dict(name='O', shape='narrow pointed oval', lat='O', grc='Ο (omicron), Θ without bar, Ω', cyr='О (o)', flip='symmetric',
           lm=dict(lat=['o'], grc=['ο', 'ω', 'θ'], cyr=['о'])),
 '×': dict(name='cross mark', shape='X-shaped cross, short arms', lat='X, or a divider', grc='Χ (chi), or a divider',
           cyr='Х (kh), or a divider', flip='symmetric',
           lm=None),            # treated as a word divider in the language tests
 '⅂': dict(name='backward Γ (7-shape)', shape='bar on top, stem hanging from its RIGHT end',
           lat='T with half its bar, or L turned upside down', grc='Γ (gamma) backward', cyr='Г (g) backward',
           flip='mirror of Γ / turned L',
           lm=dict(lat=['t', 'l'], grc=['γ', 'τ'], cyr=['г', 'т'])),
 'U': dict(name='U', shape='U-shape, open at the top', lat='U, V',
           grc='Π turned upside down; the ΟΥ ligature (Ȣ)', cyr='П turned; Ꙋ (uk); Ц or Џ without tail',
           flip='turned Π / ∩',
           lm=dict(lat=['u', 'v'], grc=['υ', 'π', 'ου'], cyr=['у', 'п', 'ц'])),
 'Δ': dict(name='triangle', shape='triangle with a flat bar across the apex', lat='A without crossbar',
           grc='Δ (delta), Α, Λ', cyr='Д (d), А, Л', flip='-',
           lm=dict(lat=['a', 'd'], grc=['δ', 'α', 'λ'], cyr=['д', 'а', 'л'])),
 'H': dict(name='H', shape='two stems and a crossbar', lat='H', grc='Η (eta)', cyr='Н (n)', flip='symmetric',
           lm=dict(lat=['h', 'n'], grc=['η', 'ν'], cyr=['н', 'и'])),
 'I': dict(name='I', shape='stem with serifs top and bottom', lat='I, J, L', grc='Ι (iota)', cyr='І (i)', flip='symmetric',
           lm=dict(lat=['i', 'j', 'l', 't'], grc=['ι', 'τ'], cyr=['и', 'т'])),
 'V': dict(name='V', shape='plain V', lat='V, U', grc='Υ, ν; Λ turned', cyr='Ѵ (izhitsa); Л turned', flip='turned Λ',
           lm=dict(lat=['v', 'u'], grc=['υ', 'ν', 'λ'], cyr=['у', 'в', 'л'])),
 'Ч': dict(name='h turned upside down', shape='long right stem, short left stem, joined low down',
           lat='h turned upside down (ɥ), or H', grc='(none; Η?)', cyr='Ч (ch)', flip='turned h',
           lm=dict(lat=['h', 'y'], grc=['η'], cyr=['ч', 'н'])),
 'S': dict(name='S', shape='S, sometimes with a tick at the top right', lat='S', grc='ς / Σ (sound), ϛ (stigma)',
           cyr='Ѕ (dz); С (sound)', flip='-',
           lm=dict(lat=['s'], grc=['σ'], cyr=['с', 'з'])),
 'E': dict(name='E', shape='E', lat='E', grc='Ε (epsilon)', cyr='Е (e)', flip='-',
           lm=dict(lat=['e'], grc=['ε'], cyr=['е'])),
 'R': dict(name='R', shape='R with a long straight leg', lat='R', grc='Ρ (sound)', cyr='Р (sound); Я is its mirror',
           flip='-', lm=dict(lat=['r', 'k'], grc=['ρ', 'κ'], cyr=['р', 'я', 'к'])),
 'Ѣ': dict(name='tall b with crossed stem', shape='stem rising above the line with a cross-stroke, bowl on the right',
           lat='Þ (thorn), b, ƀ, p', grc='ϸ (Bactrian sho), β, φ (half)', cyr='Ѣ (yat), Ь, Ђ',
           flip='-', lm=dict(lat=['b', 'p', 'th'], grc=['β', 'φ', 'ρ'], cyr=['е', 'ь', 'б'])),
 'Э': dict(name='backward E', shape='E facing left, rounded', lat='E backward (Ǝ)', grc='϶ (reversed lunate epsilon)',
           cyr='Э (e), Є', flip='mirror of E/Є', lm=dict(lat=['e'], grc=['ε'], cyr=['э', 'е'])),
 'ш': dict(name='ш / turned m', shape='three short stems joined at the bottom', lat='m turned upside down (ɯ), w',
           grc='ω (small omega)', cyr='ш (sh)', flip='turned m', lm=dict(lat=['m', 'w'], grc=['ω', 'μ'], cyr=['ш', 'м'])),
 'T': dict(name='T', shape='T', lat='T', grc='Τ (tau)', cyr='Т (t)', flip='-', lm=dict(lat=['t'], grc=['τ'], cyr=['т'])),
 'A': dict(name='A', shape='A with a bar across the apex', lat='A', grc='Α (alpha)', cyr='А (a)', flip='-',
           lm=dict(lat=['a'], grc=['α', 'λ'], cyr=['а', 'л'])),
 '⅃': dict(name='backward L (J-shape)', shape='stem with a foot pointing LEFT', lat='J, or L backward',
           grc='Γ turned upside down', cyr='Г turned', flip='mirror of L / turned Γ',
           lm=dict(lat=['j', 'l', 'i'], grc=['γ', 'ι'], cyr=['г', 'и'])),
 'N': dict(name='N', shape='N', lat='N', grc='Ν (nu)', cyr='Н (sound); И is its mirror', flip='-',
           lm=dict(lat=['n'], grc=['ν'], cyr=['н', 'и'])),
 'e': dict(name='small e', shape='a lower-case e among capitals', lat='e', grc='ε, ϵ', cyr='е, є', flip='-',
           lm=dict(lat=['e'], grc=['ε'], cyr=['е'])),
 'B': dict(name='B', shape='B', lat='B', grc='Β (beta)', cyr='В (v); Б', flip='-',
           lm=dict(lat=['b'], grc=['β'], cyr=['в', 'б'])),
 'Я': dict(name='backward R', shape='R facing left', lat='R backward', grc='(none)', cyr='Я (ya)', flip='mirror of R',
           lm=dict(lat=['r'], grc=['ρ'], cyr=['я', 'р'])),
 '†': dict(name='cross or T', shape='T whose stem rises a little above the bar', lat='T', grc='Τ', cyr='Т',
           flip='-', lm=dict(lat=['t'], grc=['τ'], cyr=['т'])),
 '+': dict(name='cross', shape='small equal-armed cross', lat='(cross)', grc='(cross)', cyr='(cross)', flip='-', lm=None),
 '?': dict(name='unreadable', shape='worn or damaged', lat='?', grc='?', cyr='?', flip='-', lm='*'),
}

# ---------------------------------------------------------------------------------------
# The glyphs, in reading order. (type, x0, y0, x1, y1, certainty, note)
# ---------------------------------------------------------------------------------------
L1 = [  # top line, y about 640-765
 ('И', 745, 640, 890, 765, 'likely', 'left stem faint, close to the frame; could be I + Λ'),
 ('∀', 893, 640, 978, 765, 'likely', 'looks like Y at first; enlarged, it is the A of line 3 turned upside down (horns = the A\'s feet)'),
 ('Б', 990, 640, 1075, 765, 'likely', 'reads like Ξ in the Reddit photo (top bar + bowl), like Б/6 in the Barnes photo'),
 ('O', 1090, 640, 1160, 765, 'sure', ''),
 ('×', 1165, 650, 1258, 760, 'sure', ''),
 ('⅂', 1262, 640, 1348, 765, 'sure', ''),
 ('U', 1355, 640, 1495, 765, 'sure', ''),
 ('Δ', 1500, 630, 1628, 765, 'sure', 'flat bar over the apex'),
 ('H', 1645, 640, 1768, 765, 'sure', ''),
 ('⅂', 1785, 640, 1888, 765, 'sure', ''),
 ('I', 1892, 640, 1998, 765, 'sure', ''),
 ('O', 2010, 650, 2098, 765, 'sure', 'small; something inside, maybe Θ'),
 ('V', 2100, 640, 2205, 765, 'doubtful', 'worn corner'),
 ('?', 2200, 640, 2265, 765, 'doubtful', 'a stroke next to the frame; maybe Λ or I'),
]
L2 = [  # middle line, y about 840-965
 ('?', 655, 880, 728, 965, 'doubtful', 'short stroke at the frame edge (L?); may not be a letter'),
 ('O', 725, 840, 805, 965, 'sure', ''),
 ('Ч', 812, 840, 918, 968, 'likely', 'H in the Reddit photo; the Barnes photo shows the right stem longer (Ч / turned h)'),
 ('⅂', 930, 840, 1010, 968, 'sure', ''),
 ('I', 1038, 840, 1118, 968, 'sure', ''),
 ('S', 1145, 840, 1228, 968, 'sure', ''),
 ('E', 1240, 840, 1338, 968, 'sure', ''),
 ('R', 1385, 840, 1492, 968, 'sure', ''),
 ('Ѣ', 1492, 812, 1570, 972, 'sure', 'the letter u/johannadambergk asked about'),
 ('V', 1580, 845, 1668, 968, 'sure', ''),
 ('⅂', 1672, 840, 1790, 968, 'sure', 'joined to the V: the V\'s right arm runs on into this bar (so also readable as Л)'),
 ('I', 1815, 840, 1902, 968, 'likely', 'top flares; could be T or Y'),
 ('Э', 1902, 845, 1990, 968, 'sure', ''),
 ('ш', 2005, 860, 2098, 968, 'sure', 'shorter than its neighbours'),
 ('S', 2102, 840, 2215, 968, 'sure', 'tick at top right'),
 ('T', 2212, 840, 2285, 968, 'sure', ''),
]
L3 = [  # bottom line, y about 1030-1165
 ('A', 650, 1030, 778, 1165, 'likely', 'triangle with a mark inside; A or Δ'),
 ('I', 788, 1030, 842, 1165, 'sure', ''),
 ('⅃', 842, 1030, 918, 1165, 'sure', 'foot points left'),
 ('U', 945, 1030, 1048, 1165, 'sure', ''),
 ('H', 1050, 1030, 1135, 1165, 'sure', ''),
 ('N', 1155, 1030, 1302, 1165, 'sure', ''),
 ('e', 1308, 1040, 1398, 1170, 'sure', 'lower-case form'),
 ('B', 1410, 1030, 1494, 1165, 'sure', ''),
 ('×', 1498, 1040, 1602, 1160, 'sure', ''),
 ('⅂', 1600, 1030, 1665, 1165, 'sure', ''),
 ('H', 1672, 1030, 1770, 1165, 'sure', ''),
 ('A', 1790, 1025, 1908, 1165, 'sure', 'bar across the apex'),
 ('R', 1912, 1030, 1998, 1165, 'likely', 'R or K'),
 ('I', 1995, 1030, 2058, 1170, 'sure', 'top flares'),
 ('×', 2062, 1045, 2152, 1160, 'sure', 'smaller, slanted'),
 ('U', 2158, 1030, 2258, 1165, 'sure', ''),
]
LAB_LEFT_UP = [
 ('O', 640, 1390, 715, 1505, 'sure', ''),
 ('†', 745, 1385, 815, 1505, 'likely', 'T or a small cross'),
 ('Я', 842, 1385, 910, 1505, 'sure', ''),
]
LAB_LEFT_DOWN = [
 ('Δ', 660, 1570, 772, 1695, 'sure', ''),
 ('⅂', 772, 1570, 830, 1695, 'sure', ''),
 ('⅂', 855, 1570, 938, 1695, 'sure', ''),
]
LAB_RIGHT_UP = [
 ('I', 1858, 1430, 1925, 1565, 'sure', 'or T'),
 ('O', 1945, 1430, 2005, 1565, 'sure', ''),
 ('A', 2020, 1430, 2132, 1565, 'sure', ''),
 ('⅂', 2135, 1430, 2230, 1565, 'sure', ''),
]
LAB_RIGHT_DOWN = [
 ('+', 1858, 1585, 1945, 1700, 'likely', 'faint in the Reddit photo, clear in the Barnes photo'),
 ('O', 1965, 1585, 2040, 1700, 'sure', ''),
 ('⅂', 2045, 1585, 2112, 1700, 'likely', ''),
 ('H', 2160, 1580, 2232, 1700, 'likely', 'H (or Ч in the Reddit photo)'),
]

GROUPS = [
 ('L1', 'Line 1 (top band)', L1),
 ('L2', 'Line 2', L2),
 ('L3', 'Line 3', L3),
 ('LU', 'Label left of the left figure, upper', LAB_LEFT_UP),
 ('LD', 'Label left of the left figure, lower', LAB_LEFT_DOWN),
 ('RU', 'Label right of the right figure, upper', LAB_RIGHT_UP),
 ('RD', 'Label right of the right figure, lower', LAB_RIGHT_DOWN),
]


def glyph_list():
    out = []
    for gid, title, items in GROUPS:
        for i, (t, x0, y0, x1, y1, cert, note) in enumerate(items):
            out.append(dict(id=f'{gid}-{i+1:02d}', group=gid, pos=i + 1, type=t,
                            box=[x0, y0, x1, y1], certainty=cert, note=note))
    return out


def main():
    gl = glyph_list()
    data = dict(source_image='src/5867cao4m1a11.jpg', box_coords='pixels of the Reddit photo (3024x4032)',
                groups=[dict(id=g, title=t) for g, t, _ in GROUPS], types=TYPES, glyphs=gl)
    json.dump(data, open(os.path.join(ROOT, 'src', 'transcription.json'), 'w'), ensure_ascii=False, indent=1)
    mark = {'sure': '', 'likely': '?', 'doubtful': '??'}
    lines = ['Transcription of the plaque inscription (Barnes Foundation A206, Reddit r/codes 8yzcl7)',
             'Letter forms written with the closest Unicode character. "?" after a form = likely, "??" = doubtful;',
             'a bare "?" = unreadable. Reading order is left to right. Checked against both photos.', '']
    for gid, title, items in GROUPS:
        row = ' '.join(it[0] + mark[it[5]] for it in items)
        lines.append(f'{title:42s} {row}')
    lines += ['', 'Notes per glyph:']
    for g in gl:
        if g['note']:
            lines.append(f"  {g['id']}  {g['type']}  ({g['certainty']}): {g['note']}")
    open(os.path.join(ROOT, 'src', 'transcription.txt'), 'w').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
