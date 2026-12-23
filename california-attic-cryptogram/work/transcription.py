"""Glyph-level transcription of the California basement-wall cryptogram
(photo: src/schmeh/Gelotti-Cryptogram-3.jpg, 750x872; boxes are in that image's pixels).

Each word = list of glyph ids. GLYPHS gives display string, reading and notes.
Run directly to print the key-consistency check and write results/transcription.json."""
import json, os, collections

GLYPHS = {
 # id      display  reading   description
 'tick':  ("ʹ",  "A",   "short slanted tick / apostrophe"),
 'tri':   ("Δ",  "C",   "triangle"),
 'hook':  ("ƅ",  "D",   "short stem on top, bulge to the right, tail curling down-left"),
 'gt':    (">",  "E",   "angle open to the left, like '>'"),
 'gt2':   (">ʹ", "EE",  "'>' with a small tick above it: doubled E"),
 'colon': (":",  "F",   "two dots, one above the other"),
 'check': ("√",  "G",   "check mark / tall-armed v"),
 'dash':  ("−",  "H",   "short horizontal dash"),
 'dot':   ("·",  "I",   "single raised dot"),
 'two':   ("ꙅ",  "L",   "z / 2-like stroke"),
 'bar':   ("|",  "M",   "vertical stroke"),
 'i':     ("i",  "IM",  "vertical stroke with a dot over it: M stroke + I dot overlaid"),
 'caret': ("ʌ",  "N",   "inverted v, like '^'"),
 'u':     ("u",  "O",   "u-shaped cup"),
 'circ':  ("○",  "ON?", "plain circle (only as a one-glyph word in line 7)"),
 'odot':  ("⊙",  "ION", "circle with a dot inside: circle + I dot overlaid"),
 'q':     ("ꝗ",  "P",   "q-like loop with a crossbar on the descender"),
 'nine':  ("9",  "R",   "9-like loop with a descender"),
 'Rlat':  ("ʀ",  "R",   "Latin-looking R (only in PORTAL)"),
 'nine_gt': ("9̲>", "ER/RE", "9 whose descender runs through a '>': R + E overlaid"),
 's':     ("ɘ",  "S",   "e-like loop lying on its side"),
 'x':     ("x",  "T",   "x / cross"),
 'star':  ("✱",  "TH/HT", "x crossed by a dash: T + H overlaid"),
 'd':     ("d",  "U",   "d-like loop with a rising stem"),
 'box':   ("▭",  "U",   "long box with a rising stem at the right end under THRU (elongated U?)"),
 'bslash':("\\", "V",   "backslash stroke"),
 'L':     ("L",  "W",   "L shape"),
 'v':     ("v",  "Y",   "v shape"),
 'struck':("≢",  "",    "scribbled-out false start (looks like D-E/V-C-I, i.e. DEVCI)"),
}

# (line, plaintext reading of the word, glyph ids, box x0,y0,x1,y1, note)
WORDS = [
 (1, "I'M",      ['i'],                                       (88,170,110,230), ""),
 (1, "HERE",     ['dash','nine_gt','gt'],                     (124,174,212,250), "the 9's tail runs through a second '>' written under it: ER ligature"),
 (2, "EIGHT",    ['gt','dot','check','star'],                 (52,248,160,300), "✱ read HT here"),
 (2, "SEVEN",    ['s','gt','bslash','gt','caret'],            (172,264,334,312), ""),
 (2, "THRU",     ['star','nine','box'],                       (338,276,438,345), "the boxed word; Schmeh: 'rectangle below the second line'"),
 (2, "EIGHT",    ['gt','dot','check','star'],                 (442,284,556,336), ""),
 (2, "FIFTEEN",  ['colon','dot','colon','x','gt2','caret'],   (564,294,704,360), "tick over the '>' = EE"),
 (3, "TWENTY",   ['x','L','gt','caret','x','v'],              (70,300,244,358), "the final v is retraced"),
 (3, "TEN",      ['x','gt','caret'],                          (258,334,356,372), ""),
 (4, "TIME",     ['x','i','gt'],                              (242,376,320,438), "i = IM again"),
 (4, "SLIP",     ['s','two','dot','q'],                       (338,384,428,442), ""),
 (4, "(struck)", ['struck'],                                  (444,374,526,432), "scribbled out; rewritten as the next word"),
 (4, "DEVICE",   ['hook','gt','bslash','dot','tri','gt'],     (530,376,662,446), ""),
 (5, "MALFUNCTION", ['bar','tick','two','colon','d','caret','tri','x','odot'], (256,430,438,490), "the U's stem runs down into line 6"),
 (5, "NEED",     ['caret','gt2','hook'],                      (452,438,548,492), ""),
 (6, "RETRIEVEL",['nine_gt','x','nine','dot','gt','bslash','gt','two'], (280,488,468,546), "9 with '>' on its tail = RE; spelled RETRIEVEL"),
 (7, "WIL",      ['L','dot','two'],                           (290,536,356,576), "WILL with one L"),
 (7, "○",        ['circ'],                                    (364,548,396,580), "the one unsettled glyph: ON by the key, BE by the sense"),
 (7, "AT",       ['tick','x'],                                (400,548,452,582), "long tick joined to an x; its tail sweeps on to the P"),
 (7, "PORTAL",   ['q','u','Rlat','x','tick','two'],           (452,550,596,602), "R written as a Latin R"),
 (8, "EIGHT",    ['gt','dot','check','star'],                 (288,578,374,618), ""),
 (8, "TWENT",    ['x','L','gt','caret','x'],                  (378,584,484,626), "no Y (TWENT[Y])"),
 (8, "THIS",     ['star','dot','s'],                          (492,600,572,630), ""),
 (8, "MONTH",    ['bar','u','caret','star'],                  (582,604,680,644), ""),
 (9, "IDN",      ['dot','hook','caret'],                      (314,644,364,694), "signature, underlined with a flourish"),
 (9, "SAHARA",   ['s','tick','dash','tick','nine','tick'],    (364,656,458,712), ""),
]

def reading(ids):
    return [GLYPHS[g][1] for g in ids]

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__))
    # key-consistency check: every glyph id must always read the same in context
    occ = collections.Counter(); ok = True
    for line, word, ids, box, note in WORDS:
        for g in ids: occ[g] += 1
        if word in ('(struck)', '○'): continue
        r = reading(ids)
        # resolve two-way ligatures by the word
        s = ''
        for g, val in zip(ids, r):
            if '/' in val:
                opts = val.split('/')
                for o in opts:
                    if word.startswith(s + o): s += o; break
                else: ok = False; print('ligature misfit', word, val)
            else: s += val
        flag = 'OK' if s == word.replace("'", '') else 'MISMATCH'
        if flag != 'OK': ok = False
        print(f"L{line} {word:12s} -> {s:12s} {flag}")
    n = sum(occ.values()) - occ['struck']
    print('glyph tokens (excluding struck-out):', n, ' distinct glyph types used:', len([g for g in occ if g != 'struck']))
    print('counts:', dict(occ.most_common()))
    print('ALL CONSISTENT' if ok else 'PROBLEMS')
    json.dump({'glyphs': {k: {'disp': v[0], 'val': v[1], 'desc': v[2], 'count': occ[k]} for k, v in GLYPHS.items()},
               'words': [dict(line=l, word=w, ids=i, box=b, note=nt) for l, w, i, b, nt in WORDS]},
              open(os.path.join(here, '..', 'results', 'transcription.json'), 'w'), ensure_ascii=False, indent=1)
