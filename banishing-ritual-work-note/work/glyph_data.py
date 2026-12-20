# Glyph-by-glyph transcription of the note (src/kz2me6debsqh1.jpeg, 3024x4032).
# Boxes are pixel x-ranges in the full photo; each text line has one y-range.
# Boxes were set by hand from the ink connected components (results/components.json,
# made by work/components.py + work/lines.py) and checked against zoomed crops.
#
# Each glyph: (x0, x1, plain, token)
#   plain  = what it stands for (letters, or a ligature like "an", "nn", "ll")
#   token  = my name for the glyph class (Unicode look-alike)
# Non-letters: plain in {"•", "-", "/", "1", "2", "#"} ("#" = crossed-out glyph), token = None.

KEY = {            # token -> plaintext
    "ᴧ":   "a",    # bare caret: capital A without its crossbar
    "ᴗ":   "a",    # once only, in ADORATION: caret drawn as a cup (uncertain)
    "δ":   "b",
    "(":   "c",    # also drawn as Γ (COLOR) and C
    "ρ":   "d",    # p-shape: d turned round
    "ı:":  "e",    # short stroke + colon
    "6":   "g",    # loop: 6 / θ / ℮ / B shapes
    "ll":  "h",    # capital H without its crossbar
    "+":   "i",    # cross, usually with a dot near it
    "ᴧᴗ":  "k",    # caret whose right leg curls into a cup, dot(s) inside
    "L·":  "l",    # L plus a dot or dash
    "W":   "m",    # M turned upside down (W or w, often a dot)
    "ᴧ̇":   "n",    # caret / arch with a dot or dash above
    "o":   "o",    # o, sometimes ⊙ (dot inside)
    "ı̇":   "p",    # short stroke with a dot above-left
    "P":   "r",    # capital R without its leg (also a slanted ϱ)
    "S":   "s",    # S, ʃ or )
    "L":   "t",    # L (t without its crossbar)
    "ʉ":   "u",    # u / oval with a bar
    "ɰ":   "w",    # w with a long first stroke dropping below the line
    "/̈":   "y",    # slanted stroke with dots or a dash above
    # ligatures
    "ᴧᴖ̇":  "an",   # caret joined to a dotted arch (BANISHING, CLEANSING)
    "ᴖᴖ̈":  "nn",   # double arch with two dots (BEGINNING)
    "Ŀ":   "ll",   # L with an extra inner stroke + dot (SPELL); maybe just l
}

LINES = [
  # (y0, y1, ink, words)
  (765, 905, "blue", [
    [(530, 570, "•", None)],
    [(612, 662, "b", "δ"), (662, 742, "an", "ᴧᴖ̇"), (745, 780, "i", "+"), (800, 834, "s", "S"),
     (842, 878, "h", "ll"), (880, 924, "i", "+"), (934, 986, "n", "ᴧ̇"), (1000, 1080, "g", "6")],
    [(1136, 1182, "r", "P"), (1182, 1228, "i", "+"), (1228, 1276, "t", "L"), (1276, 1340, "u", "ʉ"),
     (1340, 1386, "a", "ᴧ"), (1404, 1500, "l", "L·")],
    [(1576, 1634, "m", "W"), (1646, 1686, "o", "o"), (1686, 1727, "r", "P"), (1724, 1770, "n", "ᴧ̇"),
     (1772, 1810, "i", "+"), (1816, 1856, "n", "ᴧ̇"), (1866, 1918, "g", "6")],
    [(1946, 1988, "/", None)],
    [(1990, 2026, "n", "ᴧ̇"), (2026, 2072, "i", "+"), (2068, 2116, "g", "6"), (2116, 2158, "h", "ll"),
     (2150, 2270, "t", "L")],
  ]),
  (900, 1008, "blue", [
    [(672, 720, "-", None)],
    [(772, 812, "a", "ᴧ"), (818, 856, "d", "ρ"), (857, 900, "d", "ρ")],
    [(952, 996, "g", "6"), (1003, 1056, "r", "P"), (1064, 1100, "o", "o"), (1100, 1156, "u", "ʉ"),
     (1156, 1210, "n", "ᴧ̇"), (1213, 1257, "d", "ρ"), (1262, 1310, "i", "+"), (1308, 1346, "n", "ᴧ̇"),
     (1350, 1428, "g", "6")],
    [(1476, 1530, "e", "ı:"), (1538, 1590, "l", "L·"), (1597, 1650, "e", "ı:"), (1654, 1720, "m", "W"),
     (1720, 1780, "e", "ı:"), (1788, 1850, "n", "ᴧ̇"), (1858, 1956, "t", "L")],
  ]),
  (1022, 1162, "blue", [
    [(526, 562, "•", None)],
    [(598, 664, "m", "W"), (670, 716, "e", "ı:"), (720, 766, "d", "ρ"), (766, 804, "i", "+"),
     (806, 852, "t", "L"), (850, 896, "a", "ᴧ"), (898, 958, "t", "L"), (958, 1008, "i", "+"),
     (1024, 1084, "o", "o"), (1092, 1162, "n", "ᴧ̇")],
  ]),
  (1194, 1322, "blue", [
    [(630, 705, "-", None)],
    [(755, 795, "c", "("), (793, 826, "o", "o"), (831, 890, "l", "L·"), (898, 952, "o", "o"),
     (960, 1015, "r", "P")],
    [(1070, 1130, "a", "ᴧ"), (1132, 1174, "d", "ρ"), (1180, 1218, "o", "o"), (1225, 1268, "r", "P"),
     (1262, 1310, "a", "ᴗ"), (1310, 1357, "t", "L"), (1352, 1406, "i", "+"), (1404, 1460, "o", "o"),
     (1460, 1540, "n", "ᴧ̇")],
  ]),
  (1334, 1446, "blue", [
    [(646, 712, "-", None)],
    [(770, 815, "e", "ı:"), (826, 873, "n", "ᴧ̇"), (878, 930, "e", "ı:"), (950, 998, "r", "P"),
     (1004, 1052, "g", "6"), (1072, 1110, "y", "/̈")],
    [(1164, 1248, "w", "ɰ"), (1249, 1290, "o", "o"), (1300, 1350, "r", "P"), (1344, 1434, "k", "ᴧᴗ")],
  ]),
  (1430, 1532, "blue", [
    [(548, 584, "•", None)],
    [(644, 682, "p", "ı̇"), (702, 748, "r", "P"), (747, 798, "a", "ᴧ"), (826, 860, "y", "/̈"),
     (872, 932, "e", "ı:"), (936, 998, "r", "P")],
  ]),
  (1696, 1856, "blue", [
    [(564, 606, "•", None)],
    [(648, 688, "d", "ρ"), (688, 748, "a", "ᴧ"), (748, 796, "i", "+"), (794, 842, "l", "L·"),
     (850, 892, "y", "/̈")],
    [(963, 1012, "r", "P"), (1012, 1054, "e", "ı:"), (1064, 1108, "a", "ᴧ"), (1122, 1164, "d", "ρ"),
     (1164, 1210, "i", "+"), (1216, 1266, "n", "ᴧ̇"), (1266, 1340, "g", "6")],
  ]),
  (1856, 1942, "blue", [
    [(690, 758, "-", None)],
    [(792, 830, "c", "("), (822, 866, "a", "ᴧ"), (874, 900, "s", "S"), (900, 966, "t", "L"),
     (964, 1004, "i", "+"), (1008, 1076, "n", "ᴧ̇"), (1084, 1134, "g", "6")],
  ]),
  (1990, 2066, "blue", [
    [(675, 732, "-", None)],
    [(788, 842, "t", "L"), (844, 876, "a", "ᴧ"), (884, 937, "r", "P"), (946, 983, "o", "o"),
     (984, 1062, "t", "L")],
  ]),
  (2068, 2208, "blue", [
    [(681, 739, "-", None)],
    [(798, 856, "n", "ᴧ̇"), (858, 910, "u", "ʉ"), (910, 964, "m", "W"), (972, 1020, "e", "ı:"),
     (1022, 1068, "r", "P"), (1076, 1116, "o", "o"), (1115, 1176, "l", "L·"), (1177, 1221, "o", "o"),
     (1221, 1290, "g", "6"), (1304, 1376, "y", "/̈")],
  ]),
  (2376, 2576, "orange", [
    [(503, 630, "#", None)],
    [(704, 774, "w", "ɰ"), (786, 836, "e", "ı:"), (840, 896, "e", "ı:"), (904, 986, "k", "ᴧᴗ"),
     (992, 1054, "l", "L·"), (1072, 1128, "y", "/̈")],
  ]),
  (2660, 2786, "orange", [
    [(518, 540, "1", None)],
    [(594, 650, "-", None)],
    [(684, 756, "2", None)],
    [(870, 900, "s", "S"), (902, 940, "p", "ı̇"), (958, 1004, "e", "ı:"), (1032, 1150, "ll", "Ŀ")],
    [(1174, 1246, "w", "ɰ"), (1253, 1286, "o", "o"), (1295, 1345, "r", "P"), (1342, 1428, "k", "ᴧᴗ")],
  ]),
  (2946, 3100, "orange", [
    [(458, 518, "b", "δ"), (516, 568, "e", "ı:"), (576, 632, "g", "6"), (632, 670, "i", "+"),
     (684, 784, "nn", "ᴖᴖ̈"), (788, 834, "i", "+"), (840, 898, "n", "ᴧ̇"), (922, 1002, "g", "6")],
    [(1014, 1090, "/", None)],
    [(1106, 1162, "e", "ı:"), (1184, 1226, "n", "ᴧ̇"), (1238, 1302, "d", "ρ")],
    [(1380, 1421, "c", "("), (1420, 1476, "l", "L·"), (1476, 1516, "e", "ı:"), (1524, 1608, "an", "ᴧᴖ̇"),
     (1618, 1658, "s", "S"), (1662, 1712, "i", "+"), (1718, 1776, "n", "ᴧ̇"), (1800, 1896, "g", "6")],
  ]),
  (3120, 3240, "orange", [
    [(485, 582, "-", None)],
    [(656, 716, "b", "δ"), (718, 755, "a", "ᴧ"), (755, 824, "t", "L"), (828, 884, "h", "ll")],
  ]),
]

# What the writer evidently meant, line by line (for display)
READING = [
    "• Banishing ritual morning/night",
    "  – add grounding element",
    "• Meditation",
    "  – color adoration",
    "  – energy work",
    "• Prayer",
    "• Daily reading",
    "  – casting",
    "  – tarot",
    "  – numerology",
    "[crossed-out glyph] Weekly",
    "1–2 spell work",
    "beginning/end cleansing",
    "  – bath",
]
