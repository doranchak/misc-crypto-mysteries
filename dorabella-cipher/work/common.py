"""Shared data for the Dorabella analysis.

Symbol model: every glyph is 1-3 semicircles ("arcs") opening in one of 8
directions.  Orientation letters follow Hauer et al. (arXiv 2509.17950):
  A = opens right (c)        B = opens down-right     C = opens down (n, m)
  D = opens down-left        E = opens left (3)       F = opens up-left
  G = opens up (u, w)        H = opens up-right
i.e. A..H step 45 degrees clockwise on the page.
"""
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# Transcript supplied by the user (one letter per glyph, 3 lines of 29).
USER_LINES = [
    "KTMSCIBSFKUPHEPQPPITTPEGOGAUX",
    "BPBIGSFNSMPPMIAHBPUPIJXHEGFFG",
    "UXMXIJXMEJRAXMPIJHXASTAXISAGS",
]
USER = "".join(USER_LINES)

# Majority-consensus transcription of five transcribers (Schmeh 2018,
# Hartmeier 2017, Pelling 2012 + two authors), Hauer et al. 2025, Fig. 2.
HAUER = ("A2 E3 B2 A3 A1 C2 G1 A3 D1 H2 B3 F2 F1 B1 F2 C3 F2 F2 C2 E3 E3 F2 B1 H1 H2 H1 C1 B3 F3 "
         "G1 F2 G1 C2 H1 A3 D1 D2 A3 B2 F2 F2 B2 C2 C1 F1 G1 F2 B3 F2 C2 G2 F3 F1 B1 H1 D1 D1 H1 "
         "B3 F3 B2 F3 C2 G2 F3 B2 B1 G2 G3 C1 F3 B2 F2 C2 G2 F1 F3 C1 A3 E3 C1 F3 C2 A3 B1 H1 A3").split()

ORI = "ABCDEFGH"
# The user's letters are a fixed labelling: letter index = 8*(arcs-1) + slot,
# slot order of orientations C,G,A,E,B,D,H,F (verified against HAUER).
SLOT = "CGAEBDHF"
def user_letter_to_code(ch):
    i = ord(ch) - 65
    return SLOT[i % 8] + str(i // 8 + 1)
def code_to_user_letter(code):
    return chr(65 + 8 * (int(code[1]) - 1) + SLOT.index(code[0]))

USER_CODES = [user_letter_to_code(c) for c in USER]
assert len(USER) == 87 and len(HAUER) == 87
DIFFS = [i for i in range(87) if USER_CODES[i] != HAUER[i]]  # [9, 84]

# Elgar's own notebook key (1920s notebook, Elgar Birthplace; reproduced by
# Eric Sams).  Groups of three letters go clockwise round the 8 directions,
# 1-2-3 arcs within a group; I/J and U/V share a symbol.
ELGAR_GROUPS = ["ABC", "DEF", "GHI", "KLM", "NOP", "QRS", "TUW", "XYZ"]
def elgar_letter(code, rot=0, mirror=False, arcperm=(0, 1, 2)):
    o = ORI.index(code[0]); a = int(code[1]) - 1
    if mirror:
        o = (-o) % 8
    o = (o + rot) % 8
    return ELGAR_GROUPS[o][arcperm[a]]

def symbol_index(code):
    """0..23: orientation*3 + arcs-1."""
    return ORI.index(code[0]) * 3 + int(code[1]) - 1

def codes_to_string(codes):
    """Map codes to a compact symbol string (one char per glyph type) for solvers."""
    return "".join(chr(65 + symbol_index(c)) for c in codes)

# Ambiguous glyphs: positions where transcriptions disagree or the glyph is
# tilted between two directions (0-based).  From the two-way comparison
# above plus a visual check of the 1937 facsimile.
ENGLISH_FREQ = {  # standard English letter frequencies (%)
    'E': 12.7, 'T': 9.06, 'A': 8.17, 'O': 7.51, 'I': 6.97, 'N': 6.75, 'S': 6.33,
    'H': 6.09, 'R': 5.99, 'D': 4.25, 'L': 4.03, 'C': 2.78, 'U': 2.76, 'M': 2.41,
    'W': 2.36, 'F': 2.23, 'G': 2.02, 'Y': 1.97, 'P': 1.93, 'B': 1.29, 'V': 0.98,
    'K': 0.77, 'J': 0.15, 'X': 0.15, 'Q': 0.10, 'Z': 0.07}

AZ = os.path.expanduser("~/projects/github/azdecrypt-louiehelm/AZdecrypt/N-grams")
SCRATCH = "/private/tmp/claude-501/-Users-doranchak-projects-github-misc-crypto-mysteries/760810d0-037d-4d58-8178-538160dfb92f/scratchpad"
