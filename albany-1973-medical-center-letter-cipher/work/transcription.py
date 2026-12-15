"""Albany 1973 letter cipher: three transcriptions aligned glyph by glyph, plus the FBI 1973 plaintext.

Glyph numbers 1..51 follow reading order (line 1: 1-19, line 2: 20-40, line 3: 41-51); boxes are in glyph_boxes.py.

JARL  = Jarl Van Eycke's transcription shipped with AZdecrypt ("Albany medical center cipher.txt").
KLAUS = Klaus Schmeh's transcription (Cipherbrain, 2018-01-11). He reads 50 symbols: he has no symbol for the
        small tick at glyph 44 (the E of BEGINNING); a '.' is inserted here so the strings align.
MINE  = this report's reading of the Lafferty (2012, p.427) photograph. Same as Jarl's except:
        glyph 44 (a short tick, not a lightning bolt) gets its own code 't', and
        glyph 5 (circle with a low inverted-T) is NOT merged with glyph 34 (circle with a bar and two legs);
        glyph 5 gets its own code 'q'.
FBI   = FBI Laboratory report of 1973-08-10 (FBI Vault, Zodiac part 5, pp. 22-23):
        "[redacted] ALBANY MEDICAL CENTER / THIS ONLY THE BEGINNING".  '?' marks the 12 redacted (name) symbols.
"""
JARL = "41/3PzHhz/u57uZ7/5S" "60-47u4z/pzx+hPs1/u5+" "hzZz\\O//X8\\"
KLAUS = "ABCDEFGHFCIJKILMCJN" "OPQRMIRFCSFSSBTSBCIJS" "BFL.UVCCGAU"
MINE = "41/3qzHhz/u57uZ7/5S" "60-47u4z/pzx+hPs1/u5+" "hzZt\\O//X8\\"
FBI = "?" * 12 + "ALBANYMEDICALCENTERTHISONLYTHEBEGINNING"
LINES = [(0, 19), (19, 40), (40, 51)]

# short visual description of each glyph (image-verified on results/glyph_grid.png and the enlarged sheets)
DESC = {
 1: "4", 2: "box with two inner verticals", 3: "box with / diagonal", 4: "Ʒ (3-like) with a dot",
 5: "circle with a low inverted-T", 6: "lightning bolt (extra left stub)", 7: "circle with vertical + diagonals (X/Y-like)",
 8: "box with inner H-like strokes", 9: "lightning bolt", 10: "box with / diagonal", 11: "⊔", 12: "5 (detached top bar)",
 13: "7", 14: "⊔", 15: "Z", 16: "7", 17: "box with / diagonal", 18: "5", 19: "S",
 20: "lightning bolt", 21: "circle with / (∅)", 22: "oval with short bar (⊖)", 23: "4", 24: "7", 25: "⊔", 26: "4",
 27: "lightning bolt", 28: "box with / diagonal (skewed)", 29: "circle with inner vertical + hook", 30: "lightning bolt",
 31: "circle with full cross (⊕)", 32: "circle with bar and upward stem (⊥)", 33: "box with inner strokes",
 34: "circle with bar and two legs (π)", 35: "circle with inner left vertical + bar", 36: "box with inner verticals",
 37: "box with / diagonal", 38: "⊔", 39: "5 (detached top bar)", 40: "circle with cross (blurred)",
 41: "box with small inner mark", 42: "lightning bolt", 43: "Z", 44: "small tick/blob", 45: "box with \\ diagonal",
 46: "plain oval O", 47: "box with / diagonal", 48: "box with / diagonal", 49: "circle with short diagonal (θ-like)",
 50: "4 with filled triangle", 51: "box with \\ diagonal, underlined",
}

assert len(JARL) == len(KLAUS) == len(MINE) == len(FBI) == 51
