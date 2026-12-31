"""Glyph boxes (x0, y0, x1, y1 in img/decrypt.jpg pixels, 762x380) with the
transcription token and decoded letter of each glyph.  Tokens:
  ɸ ρ = P (two forms)   ⊦ = A   ξ ε = S (tall / short form)   () = O
  D = R   * = T   ⋏ = U (line 1 has an extra crossbar)   _ = L   ‾ = E
  3 = ? (B by the fragment rule)   ∿ = V   ‡ = G   · = I   Γ = N   Cⁿ = C
Words are separated by None entries.
"""

LINE_Y = [(128, 168), (158, 198), (196, 230)]

LINES = [
    [  # line 1: PASSPORT USA
        ('ɸ', 'P', 90, 112), ('⊦', 'A', 117, 132), ('ξ', 'S', 139, 153), ('ξ', 'S', 163, 178),
        ('ɸ', 'P', 184, 202), ('()', 'O', 210, 238), ('D', 'R', 250, 266), ('*', 'T', 268, 295),
        None,
        ('⋏', 'U', 329, 361), ('ε', 'S', 366, 384), ('⊦', 'A', 386, 411),
    ],
    [  # line 2: LB LEPTO LEVELS
        ('_', 'L', 94, 119), ('3', 'B', 122, 148),
        None,
        ('_', 'L', 188, 210), ('‾', 'E', 215, 231), ('ρ', 'P', 242, 258), ('*', 'T', 262, 290), ('()', 'O', 288, 316),
        None,
        ('_', 'L', 349, 368), ('‾', 'E', 372, 392), ('∿', 'V', 400, 455), ('‾', 'E', 463, 482),
        ('_', 'L', 486, 509), ('ε', 'S', 512, 536),
    ],
    [  # line 3: GET LAPTOP INSURANCE
        ('‡', 'G', 86, 117), ('‾', 'E', 121, 138), ('*', 'T', 146, 170),
        None,
        ('_', 'L', 200, 221), ('⊦', 'A', 226, 250), ('ρ', 'P', 262, 275), ('*', 'T', 276, 300),
        ('()', 'O', 300, 328), ('ρ', 'P', 337, 350),
        None,
        ('·', 'I', 378, 389), ('Γ', 'N', 394, 410), ('ε', 'S', 416, 436), ('⋏', 'U', 443, 467),
        ('D', 'R', 475, 492), ('⊦', 'A', 495, 512), ('Γ', 'N', 513, 529), ('Cⁿ', 'C', 532, 572),
        ('‾', 'E', 574, 601),
    ],
]


# printed ruled line under each cipher line, y = a*x + c (fitted on the grey
# rule pixels by measure_dashes.py); the writing slopes up to the right, so
# each glyph box follows its rule: from 34 px above it to 7 px below it.
RULES = [(-0.0290, 165.4), (-0.0283, 194.9), (-0.0286, 224.7)]
ABOVE, BELOW = 34, 7


def glyphs():
    """Yield (line, index, token, letter, box) for every glyph."""
    for li, line in enumerate(LINES):
        a, c = RULES[li]
        k = 0
        for g in line:
            if g is None:
                continue
            tok, let, x0, x1 = g
            ry = a * (x0 + x1) / 2 + c
            yield li, k, tok, let, (x0, int(round(ry - ABOVE)), x1, int(round(ry + BELOW)))
            k += 1
