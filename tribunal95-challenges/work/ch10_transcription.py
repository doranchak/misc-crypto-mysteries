# Transcription of Challenge 10 (9x9 grid). Each cell: glyph code, colour (R/G/B), overbar (1/0).
# Glyph codes (descriptive):
#  S  stick figure (small circle on a stem standing on an arch)      ~ OSA sadhe
#  T  arch with a stem rising from its middle ("inverted psi")        ~ OSA sat
#  H  two stacked U/n shapes joined by a crossbar ("H-box")           ~ OSA dhaleth
#  K  "h" shape                                                     ~ OSA kaph
#  Z  "Zhe" (Ж-like, curved legs)
#  E  open box (reversed E) with a diagonal tick inside
#  M  "B" made of two triangles on a vertical                       ~ OSA mem (mirrored)
#  8  circle with a small loop on top and a dot inside
#  G  hourglass                                                     ~ OSA zayn
#  P  "pi" with a small flag at the left foot                       ~ OSA ghayn
#  A  "pi" with arrow-like feet (r2c2)
#  Y  sideways Y (opening left, stem to the right)
#  L  corner (Gamma) with a diagonal stroke inside (r2c5)
#  F  Psi (trident)                                                  ~ OSA heth
#  W  nested U (double box open at top)
#  D  sideways "A"/flag pointing right with a cross stroke (r3c4)
#  d  small solid flag on a vertical (r4c1)                          ~ OSA daleth
#  O  circle with central dot
#  X  X                                                              ~ OSA taw
#  V  Lambda / inverted V
#  R  Gamma (r7c2)                                                   ~ OSA gimel (mirrored)
#  Q  circle with a crossed loop on top (r3c8, r4c7)
#  U  squared psi (U with a stem through the bottom)
#  3  zigzag / sideways 3 (r8c9)                                     ~ OSA shin
#  N  boxed reversed-E nested (r5c8)
#  u  U with a diagonal tick inside (r7c8)
GRID = [
 # row 1
 [('S','B',0),('T','G',0),('H','B',1),('K','R',1),('Z','R',0),('E','G',0),('M','G',0),('8','R',0),('G','B',0)],
 [('P','R',0),('A','R',1),('H','G',1),('Y','G',0),('L','G',0),('K','B',0),('P','R',0),('K','G',0),('P','G',0)],
 [('S','R',1),('U','R',1),('W','G',0),('D','B',0),('F','R',0),('S','G',1),('M','R',0),('Q','B',1),('U','B',0)],
 [('d','G',0),('H','R',0),('E','R',0),('G','R',0),('Z','B',1),('T','R',0),('Q','B',0),('F','R',1),('F','B',0)],
 [('Y','R',1),('W','G',1),('T','B',0),('S','R',1),('T','G',0),('P','G',0),('D','R',1),('N','R',1),('F','B',0)],
 [('D','B',0),('O','B',1),('W','G',0),('d','R',0),('E','B',0),('F','G',1),('P','B',1),('F','R',0),('X','R',0)],
 [('W','R',1),('R','R',0),('8','G',0),('O','R',0),('U','B',1),('K','B',1),('Y','R',0),('u','R',0),('M','G',1)],
 [('W','G',0),('M','G',0),('X','G',1),('U','B',0),('W','R',1),('E','G',1),('M','G',0),('Y','G',1),('3','B',0)],
 [('Y','B',0),('O','G',0),('Z','R',0),('E','G',0),('V','G',0),('Z','G',0),('Y','R',0),('O','R',0),('O','B',0)],
]
if __name__ == '__main__':
    from collections import Counter
    flat = [c for row in GRID for c in row]
    print(len(flat))
    print('glyphs', Counter(g for g, _, _ in flat).most_common())
    print('colours', Counter(c for _, c, _ in flat))
    print('bars', Counter(b for _, _, b in flat))
    print('colour x bar', Counter((c, b) for _, c, b in flat))
    for row in GRID: print(' '.join(f'{g}{c}{"^" if b else " "}' for g, c, b in row))
