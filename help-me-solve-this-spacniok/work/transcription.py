"""Transcription of the note (photo rotated 90 deg counter-clockwise = img/ccw_full.jpg).
Each glyph: (class id, generous box x0,y0,x1,y1 in ccw_full.jpg pixels). Reading order: left to right, top to bottom."""
LINES = [
 # line 1: WISIOREK
 [('W',(830,600,1200,870)),('I',(1260,600,1430,870)),('S',(1470,580,1740,870)),('I',(1750,600,1910,870)),
  ('O',(1980,600,2150,870)),('R',(2190,600,2340,870)),('E',(2410,600,2560,870)),('K',(2590,600,2760,870))],
 # line 2: M. E?ODREGO
 [('M',(980,880,1190,1110)),('dot',(1210,1000,1290,1110)),('E',(1360,880,1490,1110)),('J',(1550,880,1670,1110)),
  ('O',(1790,880,1950,1110)),('D',(1960,880,2140,1110)),('R',(2170,880,2290,1110)),('E',(2330,880,2450,1110)),
  ('G1',(2500,880,2600,1110)),('O',(2650,880,2790,1110))],
 # line 3: (PAMIĄTKA
 [('(',(890,1330,1000,1650)),('P',(1040,1330,1180,1650)),('A',(1240,1330,1410,1650)),('M',(1500,1330,1660,1630)),
  ('I',(1730,1330,1860,1630)),('AQ',(1930,1320,2140,1580)),('T',(2170,1320,2330,1600)),('K',(2380,1330,2520,1620)),
  ('A',(2600,1340,2760,1580))],
 # line 4 (centred, between lines 3 and 5): PO
 [('P',(1520,1640,1700,1800)),('O',(1760,1640,1910,1800))],
 # line 5: GODZINACH)
 [('G2',(1190,1840,1370,2110)),('O',(1440,1840,1590,2110)),('D',(1630,1860,1800,2100)),('Z',(1860,1860,2070,2100)),
  ('I',(2100,1850,2260,2060)),('N',(2265,1870,2400,2080)),('A',(2450,1850,2595,2090)),('C',(2640,1900,2730,2060)),
  ('H',(2740,1860,2870,2070)),(')',(2920,1780,3040,2110))],
]
# class -> (reading, Phoenician source letter or description, certainty)
KEY = {
 'A':  ('A', 'aleph 𐤀', 'sure'),
 'AQ': ('Ą', 'aleph turned on its side (a variant of A)', 'sure from context'),
 'C':  ('C', 'small arc (not a Phoenician letter)', 'sure from context'),
 'D':  ('D', 'dalet 𐤃', 'sure'),
 'E':  ('E', 'he 𐤄', 'sure'),
 'G1': ('G', 'gimel 𐤂', 'probable (only in line 2)'),
 'G2': ('G', 'qof 𐤒', 'sure from context'),
 'H':  ('H', 'ḥet 𐤇', 'sure'),
 'I':  ('I', 'yod 𐤉 (drawn as two bars on a stem)', 'sure'),
 'J':  ('?', 'unidentified hook, maybe lamed 𐤋 mirrored (L / Ł?)', 'unknown'),
 'K':  ('K', 'kaf 𐤊', 'sure'),
 'M':  ('M', 'mem 𐤌', 'sure'),
 'N':  ('N', 'nun 𐤍', 'sure from context'),
 'O':  ('O', 'circle with a bar: tet 𐤈 or ʿayin 𐤏', 'sure'),
 'P':  ('P', 'pe 𐤐', 'sure'),
 'R':  ('R', 'resh 𐤓', 'sure'),
 'S':  ('S', 'slanted stroke + bowl (maybe ṣade 𐤑)', 'sure from context'),
 'T':  ('T', 'taw 𐤕 (old X form)', 'sure'),
 'W':  ('W', 'shin 𐤔 (W-shaped), cursive', 'sure from context'),
 'Z':  ('Z', 'zayin 𐤆', 'sure'),
 'dot':('.', 'full stop', 'sure'),
 '(':  ('(', 'parenthesis', 'sure'),
 ')':  (')', 'parenthesis', 'sure'),
}
