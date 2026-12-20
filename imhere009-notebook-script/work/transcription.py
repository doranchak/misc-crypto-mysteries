"""Line-by-line reading of the r/codes 18q794h sample (u/ImHere009), made with the
author's own key (r/neography 18unkkk, comment kfln5p3).

Each line is a list of written words.  A word is given as the English it spells,
optionally followed by '|' and a glyph-token spelling where the writer used a
contraction (digraph glyph, -ING/-ED stroke, final-S curl, double-letter slope,
CK slope, apostrophe dip).  Glyph tokens (see key.json):
  consonants      B C D F G H J K L M N P QU R S T V W X Y Z
  digraphs        SH TH WH CH ST THE
  vowels          a e i o u            (plain, between consonants)
  rotated vowels  a< e< ...            (counter-clockwise: before the first consonant)
                  a> e> ...            (clockwise: after the last consonant)
  marks           =2   double the previous letter (line sloping down)
                  CK/  CK (line sloping up)
                  ~S   final S as a curl on the bar
                  /ING -ing stroke through the bar
                  |ED  short vertical at the end of the bar
                  '    apostrophe (dip in the bar)
  punctuation     . ^   , |   " corner brackets   ? v   ! x   ; ~v
"""
import json, os, sys

LINES = [
    # line 1
    "THIS|TH i S  IS|i< S  A|a<_  SAMPLE|S a M P L e>  TEXT|T e X T  OF|o< F  THE|THE  CODE|C o D e>  "
    "I|i<_  USE|u< S e>  TO|T o>  WRITE|W R i T e>  NOTES|N o T e ~S  TO|T o>",
    # line 2
    "MYSELF|M Y S e L F  THAT|TH a T  I|i<_  DON'T|D o N ' T  WANT|W a N T  OTHERS|o< TH e R ~S  "
    "TO|T o>  BE|B e>  ABLE|a< B L e>  TO|T o>  READ.|R e a D .",
    # line 3
    "FOR|F o R  THE|THE  MOST|M o ST  PART|P a R T  EVERY|e< V e R Y  LETTER|L e T =2 e R  IS|i< S  "
    "SUBSTITUTED|S u B ST i T u T e D  FOR|F o R  A|a<_  [ink blot]|BLOT",
    # line 4
    "SYMBOL.|S Y M B o L .  THERE|TH e R e>  ARE|a< R e>  CASES|C a S e ~S  WHERE|WH e R e>  "
    "SOME|S o M e>  LETTERS|L e T =2 e R ~S  ARE|a< R e>  COMBINED|C o M B i N e D  WHICH|WH i CH",
    # line 5
    "CAN|C a N  BE|B e>  SEEN|S e =2 N  IN|i< N  THE|THE  WORD|W o R D  \"WHICH\".|\" WH i CH \" .  "
    "COMMON|C o M =2 o N  LETTER|L e T =2 e R  PAIRS|P a i R ~S  WERE|W e R e>  JOINED|J o i N e D  "
    "TOGETHER|T o G e TH e R",
    # line 6
    "LIKE|L i K e>  IN|i< N  THE|THE  WORDS|W o R D ~S  \"THAT\",|\" TH a T \" ,  \"WHEN\",|\" WH e N \" ,  "
    "AND|a< N D  \"START\".|\" ST a R T \" .  WORD|W o R D  ENDINGS|e< N D i N G ~S  CAN|C a N  "
    "ALSO|a< L S o>",
    # line 7
    "BE|B e>  REPLACED.|R e P L a C e D .  INSTEAD|i< N ST e a D  OF|o< F  \"HAVING\"|\" H a V i N G \"  "
    "YOU|Y o> u>  CAN|C a N  JUST|J u ST  WRITE|W R i T e>  \"HAV[ING]\"|\" H a V /ING \"  AND|a< N D  "
    "INSTEAD|i< N ST e a D  OF|o< F",
    # line 8
    "\"JUMPED\"|\" J u M P e D \"  YOU|Y o> u>  CAN|C a N  WRITE|W R i T e>  \"JUMP[ED]\".|\" J u M P |ED \" .  "
    "THIS|TH i S  SUBREDDIT|S u B R e D =2 i T  HAS|H a S  BEEN|B e =2 N  "
    "RECOMMENDED|R e C o M =2 e N D |ED  TO|T o>",
    # line 9
    "ME|M e>  LATELY,|L a T e L Y ,  SO|S o>  I|i<_  WANT|W a N T  TO|T o>  SEE|S e =2  IF|i< F  "
    "YOU|Y o> u>  ALL|a< L =2  CAN|C a N  CRACK|C R a CK/  THE|THE  CODE.|C o D e> .  I|i<_  "
    "DON'T|D o N ' T  KNOW|K N o W",
    # line 10
    "WHAT|WH a T  ELSE|e< L S e>  TO|T o>  WRITE|W R i T e>  BUT|B u T  A|a<_  LOT|L o T  OF|o< F  "
    "SAMPLE|S a M P L e>  TEXT|T e X T  INCLUDES|i< N C L u D e ~S  QUICK|QU i CK/  FOXES|F o X e ~S  "
    "AND|a< N D",
    # line 11
    "LAZY|L a Z Y  DOGS.|D o G ~S .",
    # line 12 (indented sign-off)
    "I|i<_  HOPE|H o P e>  YOU|Y o> u>  ENJOYED|e< N J o Y |ED  MY|M Y  CODE|C o D e>",
]


def parse():
    out = []
    for n, line in enumerate(LINES, 1):
        words = []
        for item in [w for w in line.split("  ") if w.strip()]:
            text, _, glyphs = item.strip().partition("|")
            words.append({"text": text, "glyphs": glyphs.split()})
        out.append({"line": n, "words": words})
    return out


if __name__ == "__main__":
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    data = parse()
    with open(os.path.join(root, "results", "transcription.json"), "w") as f:
        json.dump(data, f, indent=1)
    plain = "\n".join(" ".join(w["text"] for w in l["words"]) for l in data)
    with open(os.path.join(root, "results", "plaintext.txt"), "w") as f:
        f.write(plain + "\n")
    print(plain)
    print(sum(len(l["words"]) for l in data), "written words")
