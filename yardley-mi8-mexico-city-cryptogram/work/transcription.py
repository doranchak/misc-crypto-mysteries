"""Glyph-by-glyph transcription of Yardley's 'personal cipher' (American Black Chamber, 1931, p. 205).
Boxes are (x0,y0,x1,y1) in pixels of img/Yardley-Cryptogram.png (Schmeh's 614x733 scan).
Each entry: (code, box, reading).  A list inside a line = one word.
Run:  python -I transcription.py <out.json>"""
import json, sys

# glyph code -> (unicode look-alike, description)
GLYPHS = {
 'Ao': ('⊙', 'circle with dot inside'),
 'Bu': ('∸', 'short dash, dot above'),
 'Cd': ('−̣', 'short dash, dot below'),
 'Ct': ('+̣', 'short dash, dot below, small tick above (MEXICO only)'),
 'Dd': ('÷', 'short dash, dots above and below'),
 'Ee': ('·/', 'slash, dot on its left'),
 'Ev': ('·|', 'upright stroke, dot on its left (E of THESE; same shape as L)'),
 'Jj': ('·∕', 'long slash, dot on its left (twice the size of E)'),
 'Gi': ('Ͼ', 'C-curve, dot inside'),
 'Go': ('·C', 'C-curve, dot outside on the left'),
 'G2': ('C¨', 'C-curve, two dots inside'),
 'Hd': ('◪', 'quadrilateral with a diagonal'),
 'Ho': ('⏢', 'quadrilateral, no diagonal (HARD)'),
 'Hp': ('▱', 'parallelogram (header)'),
 'It': ('Λ', 'triangle / caret (Λ, ◁)'),
 'Iq': ('◿', 'triangle with extra stroke, dot (MEXICO)'),
 'Ll': ('·|', 'upright or back-slanted stroke, dot on its left'),
 'Mm': ('|·', 'upright or back-slanted stroke, dot on its right'),
 'Ni': ('Ͽ', 'reversed C, dot inside'),
 'Oo': ('Ↄ·', 'reversed C, dot outside on the right'),
 'O0': ('Ↄ', 'reversed C, no dot'),
 'Rr': ('+', 'cross'),
 'Ss': ('X', 'saltire / X'),
 'Tt': ('≠', 'slanted stroke with two bars'),
 'Uu': ('ㄣ', '7-like hooked stroke'),
 'Ww': ('♀', 'loop with a tail (like 9)'),
 'Xv': ('▽', 'down-pointing triangle'),
 'Yp': ('φ', 'circle crossed by a long stroke'),
 'Yb': ('⌶', 'flat rectangle with upright ends'),
 'SL': ('/', 'very long slash (line 1, after G)'),
 'nT': ('T', 'date sign T'),
 'nV': ('V', 'date sign V'),
 'n3': ('⁝', 'date sign: three dots in a column'),
 'n2': ('//', 'date sign: two parallel slashes'),
 'hy': ('—', 'dash between date parts'),
 'xi': ('¡', 'inverted exclamation mark'),
 'ex': ('!', 'exclamation mark'),
}

LINES = [
 # 0 header: three glyphs, each followed by a period
 [[('Hp', (205, 36, 245, 61), 'H.'), ('Ww', (263, 33, 288, 60), 'W.'), ('It', (301, 35, 330, 57), 'I.')]],
 # 1
 [[('Mm', (211, 67, 245, 95), 'M'), ('Ee', (241, 69, 259, 95), 'E'), ('Xv', (269, 69, 291, 94), 'X'),
   ('Iq', (287, 68, 316, 92), 'I'), ('Ct', (313, 70, 341, 90), 'C'), ('Oo', (342, 67, 365, 91), 'O')],
  [('G2', (374, 61, 404, 94), 'G'), ('SL', (398, 33, 427, 111), 'E?')],
  [('Cd', (425, 66, 467, 89), 'C'), ('It', (468, 58, 503, 90), 'I'), ('Tt', (503, 58, 533, 97), 'T'),
   ('Yp', (531, 53, 567, 104), 'Y')]],
 # 2
 [[('Ww', (89, 130, 148, 181), 'W'), ('Ee', (148, 143, 185, 190), 'E')],
  [('Ao', (206, 145, 247, 184), 'A'), ('Rr', (248, 149, 278, 186), 'R'), ('Ee', (281, 149, 310, 188), 'E')],
  [('Dd', (345, 149, 387, 186), 'D'), ('Oo', (394, 151, 427, 179), 'O'), ('It', (431, 150, 462, 180), 'I'),
   ('Ni', (469, 146, 495, 175), 'N'), ('Gi', (497, 146, 525, 175), 'G')]],
 # 3
 [[('Ww', (23, 215, 62, 258), 'W'), ('Ee', (56, 226, 89, 259), 'E')],
  [('Ll', (96, 232, 116, 264), 'L'), ('Ll', (121, 234, 141, 268), 'L')],
  [('Oo', (166, 238, 191, 266), 'O'), ('Ni', (198, 239, 230, 271), 'N')],
  [('Oo', (246, 246, 281, 271), 'O'), ('Uu', (286, 247, 308, 272), 'U'), ('Rr', (306, 250, 330, 272), 'R')],
  [('Jj', (341, 243, 397, 289), 'J'), ('Oo', (393, 252, 423, 280), 'O'), ('Bu', (436, 253, 466, 273), 'B')],
  [('Go', (486, 251, 528, 276), 'G'), ('Ee', (527, 252, 553, 280), 'E'), ('Tt', (555, 252, 595, 286), 'T')]],
 # 4
 [[('Ho', (17, 301, 47, 331), 'H'), ('Ao', (51, 308, 77, 331), 'A'), ('Rr', (81, 311, 102, 335), 'R'),
   ('Dd', (108, 312, 134, 338), 'D')],
  [('Oo', (148, 313, 173, 336), 'O'), ('Ni', (179, 313, 201, 337), 'N')],
  [('Tt', (221, 313, 255, 339), 'T'), ('Hd', (254, 313, 285, 337), 'H'), ('Ee', (285, 314, 304, 339), 'E'),
   ('Mm', (308, 318, 329, 345), 'M')],
  [('O0', (362, 317, 388, 343), 'O'), ('Uu', (394, 313, 414, 344), 'U'), ('Rr', (410, 310, 441, 344), 'R')],
  [('Ao', (461, 317, 491, 345), 'A'), ('It', (489, 319, 522, 345), 'I'), ('Mm', (520, 318, 540, 353), 'M')],
  [('It', (546, 318, 575, 346), 'I'), ('Ss', (571, 321, 590, 347), 'S')]],
 # 5
 [[('Tt', (16, 380, 49, 406), 'T'), ('Oo', (50, 380, 74, 403), 'O')],
  [('Cd', (99, 389, 128, 406), 'C'), ('Ee', (139, 381, 162, 409), 'E'), ('Ni', (165, 383, 190, 407), 'N'),
   ('Dd', (204, 380, 227, 406), 'D')],
  [('Tt', (257, 378, 296, 414), 'T'), ('Hd', (294, 380, 325, 407), 'H'), ('Ee', (323, 380, 345, 409), 'E'),
   ('Mm', (350, 386, 371, 413), 'M')],
  [('Tt', (395, 382, 433, 415), 'T'), ('Oo', (434, 385, 463, 409), 'O')],
  [('Hd', (471, 383, 510, 412), 'H'), ('Ee', (509, 385, 530, 412), 'E'), ('Ll', (525, 385, 548, 414), 'L'),
   ('Ll', (546, 383, 570, 415), 'L')]],
 # 6
 [[('Tt', (18, 444, 60, 485), 'T'), ('Hd', (59, 448, 99, 487), 'H'), ('Ev', (100, 460, 124, 490), 'E'),
   ('Ss', (128, 456, 155, 486), 'S'), ('Ee', (154, 457, 182, 489), 'E')],
  [('Ni', (215, 456, 248, 492), 'N'), ('Oo', (251, 461, 292, 496), 'O'), ('Tt', (296, 457, 336, 501), 'T'),
   ('Ee', (333, 466, 360, 501), 'E')],
  [('Ww', (382, 458, 419, 499), 'W'), ('Ao', (418, 467, 451, 496), 'A'), ('Ss', (454, 470, 478, 497), 'S')],
  [('Mm', (504, 470, 528, 510), 'M'), ('Ao', (533, 475, 561, 503), 'A'), ('Dd', (563, 475, 585, 499), 'D'),
   ('Ee', (585, 476, 604, 504), 'E')]],
 # 7
 [[('Tt', (15, 506, 55, 547), 'T'), ('Hd', (53, 511, 90, 551), 'H'), ('Ee', (84, 517, 110, 549), 'E')],
  [('nT', (162, 523, 200, 552), '?'), ('hy', (200, 529, 243, 544), '-'), ('nV', (249, 523, 284, 560), '?'),
   ('hy', (284, 534, 330, 547), '-'), ('n3', (345, 523, 365, 555), '?'), ('n2', (362, 525, 401, 561), '?'),
   ('n3', (397, 529, 417, 561), '?'), ('nT', (429, 529, 466, 566), '?')]],
 # 8
 [[('Ee', (15, 573, 47, 608), 'E')],
  [('Ao', (66, 570, 99, 605), 'A'), ('Ni', (113, 570, 143, 601), 'N'), ('Gi', (147, 572, 172, 602), 'G'),
   ('Rr', (193, 578, 222, 601), 'R'), ('Yb', (266, 581, 320, 611), 'Y')],
  [('xi', (353, 583, 378, 614), '¡'), ('ex', (383, 588, 409, 623), '!')]],
]
EXTRA = {
 'squiggle': (285, 3, 322, 37),     # mark above the header, unread (M? / V9?)
 'underline': (475, 345, 537, 353), # under AIM
 'rule': (79, 636, 492, 685),       # long line above the signature
 'signature': (219, 660, 443, 732), # '.II.G I' in ordinary script, unread
}

if __name__ == '__main__':
    out = dict(glyphs={k: dict(look=v[0], desc=v[1]) for k, v in GLYPHS.items()},
               lines=[[[dict(code=c, box=b, read=r) for c, b, r in w] for w in line] for line in LINES],
               extra=EXTRA)
    json.dump(out, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
    for line in LINES:
        print(' '.join(''.join(r for _, _, r in w) for w in line))
