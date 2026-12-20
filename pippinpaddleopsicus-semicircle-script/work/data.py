"""Transcription data for u/pippinpaddleopsicus's semicircle script (r/codes 1b4bm00).

Coordinates: each figure's main diagonal is given by three points (lower-left end LL,
junction J, top end T) measured on a zoomed crop; CROPS maps the crop back to the
full-resolution photo (2822 x 2328).

Marks are listed from the lower-left end of a semicircle's diameter to its upper-right end
(the reading order of the marks inside one semicircle does not matter for the lookup).
Mark codes:
  d  = dot on the arc            c  = small open circle on the arc
  b  = "bullseye" (small circle with a dot in it)
  rd / rc / rb = the same mark with a straight line from the circle's centre to it
  cc = two concentric open circles
Each mark carries its approximate position t along the arc (0 = lower-left end, 1 = upper-right end).
"""

F = 2822 / 1600  # view-to-full scale used when the crops were made

# crop kind -> (view box, output max side)
CROPS = {
    'GOOD':   ((110, 50, 330, 270), 800),
    'JOB':    ((335, 85, 540, 280), 800),
    'REDDIT': ((610, 85, 810, 300), 900),
    'USER':   ((825, 80, 1010, 290), 800),
    'SPHINX': ((85, 345, 340, 535), 1000),
    'OF':     ((355, 365, 535, 530), 800),
    'BLACK':  ((555, 360, 735, 535), 950),
    'QUARTZ': ((765, 350, 935, 535), 950),
    'JUDGE':  ((960, 365, 1150, 535), 950),
    'MY':     ((1160, 390, 1340, 530), 800),
    'VOW':    ((1345, 390, 1515, 555), 800),
    'HAVE':   ((55, 610, 250, 795), 800),
    'A':      ((345, 625, 525, 775), 800),
    'NICE':   ((545, 625, 725, 795), 800),
    'DAY':    ((755, 625, 935, 795), 800),
    'LAST':   ((220, 880, 520, 1225), None),   # special: grid crop (388,1552)+p/2
}

# LL end, junction, top end, in crop coordinates
AXES = {
    'GOOD':   ((175, 640), (430, 400), (680, 165)),
    'JOB':    ((140, 590), (395, 345), (655, 80)),
    'REDDIT': ((120, 670), (400, 400), (690, 140)),
    'USER':   ((70, 665), (320, 430), (560, 190)),
    'SPHINX': ((290, 600), (565, 365), (840, 110)),
    'OF':     ((50, 610), (355, 330), (655, 60)),
    'BLACK':  ((105, 760), (450, 450), (800, 115)),
    'QUARTZ': ((60, 820), (410, 520), (740, 190)),
    'JUDGE':  ((95, 735), (410, 440), (705, 150)),
    'MY':     ((60, 570), (345, 315), (600, 70)),
    'VOW':    ((115, 640), (390, 375), (675, 85)),
    'HAVE':   ((95, 635), (395, 370), (700, 110)),
    'A':      ((65, 630), (380, 350), (695, 55)),
    'NICE':   ((120, 660), (425, 365), (720, 90)),
    'DAY':    ((105, 650), (405, 375), (690, 80)),
    'LAST':   ((205, 805), (495, 550), (745, 325)),
}

# extra loops (letters 5+), label positions in crop coordinates
LOOPS = {
    'REDDIT': [('I', (700, 560)), ('T', (540, 760))],
    'SPHINX': [('N/X', (730, 520)), ('X/N', (110, 520))],
    'QUARTZ': [('T/Z', (590, 700)), ('Z/T', (130, 200))],
}

# The four main semicircles are read in this order (a figure-eight traced from the top end):
ORDER = ['UR-LR', 'LL-LR', 'LL-UL', 'UR-UL']
ORDER_TEXT = {
    'UR-LR': 'upper circle, lower-right half',
    'LL-LR': 'lower circle, lower-right half',
    'LL-UL': 'lower circle, upper-left half',
    'UR-UL': 'upper circle, upper-left half',
}

# Figure transcription: (word as intended, row, [(slot, letter, marks, note)])
FIGURES = [
    ('GOOD', 1, [('UR-LR', 'G', 'c d', ''), ('LL-LR', 'O', 'b d', ''), ('LL-UL', 'O', 'b d', ''), ('UR-UL', 'D', 'd rd', '')]),
    ('JOB', 1, [('UR-LR', 'J', 'd c', ''), ('LL-LR', 'O', 'b d', ''), ('LL-UL', 'B', 'rd', '')]),
    ('REDDIT', 1, [('UR-LR', 'R', 'd d d c', ''), ('LL-LR', 'E', 'd', ''), ('LL-UL', 'D', 'd rd', ''), ('UR-UL', 'D', 'd rd', ''),
                   ('loop', 'I', 'rc', 'right-hand loop'), ('loop', 'T', 'd rb d ?', 'bottom loop, tentative')]),
    ('USER', 1, [('UR-LR', 'U', 'd d rc', 'a third bump next to the circle may be a third dot'), ('LL-LR', 'S', 'c rd c', ''),
                 ('LL-UL', 'E', 'd', ''), ('UR-UL', 'R', 'd d d c', '')]),
    ('SPHINX', 2, [('UR-LR', 'S', 'c rd c', ''), ('LL-LR', 'P', 'c rd d', 'last dot may only be where a loop joins'),
                   ('LL-UL', 'H', 'c', ''), ('UR-UL', 'I', 'rc', ''),
                   ('loop', 'N/X', '(none)', 'lower-right loop, no marks'), ('loop', 'X/N', 'cc', 'left loop, two concentric circles')]),
    ('OF', 2, [('UR-LR', 'O', 'b d', 'the dot is drawn extra large'), ('LL-LR', 'F', 'rd d d', '')]),
    ('BLACK', 2, [('UR-LR', 'B', 'rd', ''), ('LL-LR', 'A', 'd d d', ''), ('LL-UL', 'C', 'd d', ''), ('UR-UL', 'K', 'c rd', '')]),
    ('QUARTZ', 2, [('UR-LR', 'Q', 'd (near lower-left end)', 'the dot may belong to the loop that starts there'),
                   ('LL-LR', 'U', 'd d rc', ''), ('LL-UL', 'A', 'd d d', ''), ('UR-UL', 'R', 'd d d c', ''),
                   ('loop', 'T/Z', '?', 'lower-right loop'), ('loop', 'Z/T', '?', 'upper-left loop')]),
    ('JUDGE', 2, [('UR-LR', 'J', 'd c', ''), ('LL-LR', 'U', 'd d rc', ''), ('LL-UL', 'D', 'rd', 'drawn like B: the D dot is missing'),
                  ('UR-UL', 'E', 'd', '')]),
    ('MY', 2, [('UR-LR', 'M', 'd d c', ''), ('LL-LR', 'Y', 'rb', '')]),
    ('VOW', 2, [('UR-LR', 'V', 'rb', ''), ('LL-LR', 'O', 'b d', ''), ('LL-UL', 'W', 'b', '')]),
    ('HAVE', 3, [('UR-LR', 'H', 'c', ''), ('LL-LR', 'A', 'd d d', ''), ('LL-UL', 'V', 'rb', ''), ('UR-UL', 'E', 'd', '')]),
    ('A', 3, [('UR-LR', 'A', 'd d d', '')]),
    ('NICE', 3, [('UR-LR', 'N', 'd (near upper-right end)', ''), ('LL-LR', 'I', 'rc', ''), ('LL-UL', 'C', 'd d', ''), ('UR-UL', 'E', 'd', '')]),
    ('DAY', 3, [('UR-LR', 'D', 'd rd', ''), ('LL-LR', 'A', 'd d d', ''), ('LL-UL', 'Y', 'rb', '')]),
    ('SESQUIPEDALIANISM', 4, [('UR-LR', 'S', 'c rd c', ''), ('LL-LR', 'E', 'd', ''), ('LL-UL', 'S', 'c rd c', ''),
                              ('UR-UL', 'Q', 'd (near lower-left end)', ''),
                              ('loop', 'UIPEDALIANISM', '', 'the other 13 letters sit on the outer loops; not traced one by one')]),
]

# Glyph table: letter -> (marks with positions, confidence, attestations)
# confidence: clear = two or more matching copies; single = one clean copy;
#             tentative = only in a crowded multi-loop figure; none = not identified
GLYPHS = {
    'A': ([('d', .20), ('d', .48), ('d', .78)], 'clear', 'A, HAVE, DAY, BLACK, QUARTZ'),
    'B': ([('rd', .50)], 'clear', 'JOB, BLACK (and JUDGE, where D is drawn this way)'),
    'C': ([('d', .22), ('d', .74)], 'clear', 'NICE, BLACK'),
    'D': ([('d', .25), ('rd', .52)], 'clear', 'GOOD, REDDIT x2, DAY'),
    'E': ([('d', .50)], 'clear', 'HAVE, NICE, USER, JUDGE, REDDIT, last word'),
    'F': ([('rd', .50), ('d', .63), ('d', .76)], 'single', 'OF'),
    'G': ([('c', .42), ('d', .75)], 'single', 'GOOD (missing from JUDGE)'),
    'H': ([('c', .50)], 'clear', 'HAVE, SPHINX'),
    'I': ([('rc', .50)], 'clear', 'NICE, SPHINX, REDDIT'),
    'J': ([('d', .28), ('c', .63)], 'clear', 'JOB, JUDGE'),
    'K': ([('c', .27), ('rd', .51)], 'single', 'BLACK'),
    'L': ([], 'none', 'missing from BLACK; somewhere on the last word\'s loops'),
    'M': ([('d', .19), ('d', .38), ('c', .68)], 'single', 'MY'),
    'N': ([('d', .84)], 'single', 'NICE (single dot near the upper-right end)'),
    'O': ([('b', .35), ('d', .67)], 'clear', 'GOOD x2, JOB, OF, VOW'),
    'P': ([('c', .26), ('rd', .52), ('d', .76)], 'tentative', 'SPHINX'),
    'Q': ([('d', .25)], 'clear', 'QUARTZ, last word (single dot near the lower-left end)'),
    'R': ([('d', .20), ('d', .40), ('d', .60), ('c', .82)], 'clear', 'USER, REDDIT, QUARTZ'),
    'S': ([('c', .25), ('rd', .50), ('c', .75)], 'clear', 'USER, SPHINX, last word x2'),
    'T': ([('d', .25), ('rb', .50), ('d', .75)], 'tentative', 'REDDIT bottom loop'),
    'U': ([('d', .18), ('d', .34), ('rc', .53)], 'clear', 'USER, QUARTZ, JUDGE'),
    'V': ([('rb', .50)], 'clear', 'VOW, HAVE'),
    'W': ([('b', .50)], 'single', 'VOW'),
    'X': ([('cc', .50)], 'tentative', 'SPHINX left loop (or N/X swapped)'),
    'Y': ([('rb', .50)], 'clear', 'MY, DAY: looks the same as V in the photo'),
    'Z': ([], 'none', 'on one of QUARTZ\'s outer loops; not resolved'),
}

# Roman-numeral reading: read the marks from the upper-right end, d=I, c=V, b=X;
# a radial line anywhere in the letter adds 10.
ROMAN = {'E': 1, 'C': 2, 'A': 3, 'G': 4, 'H': 5, 'J': 6, 'M': 7, 'R': 8, 'O': 9, 'W': 10,
         'B': 11, 'D': 12, 'F': 13, 'K': 14, 'I': 15, 'U': 17, 'S': 19, 'V': 20, 'Y': 20}
