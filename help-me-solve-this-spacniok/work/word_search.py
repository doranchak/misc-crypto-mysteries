"""Pattern searches over the SJP 'slowa do gier' list (all inflected Polish forms).
Usage: python3.11 -I work/word_search.py /path/to/slowa.txt > results/word_search.txt
Word list: https://sjp.pl/sl/growy/ (sjp-20261204.zip, 3,266,731 forms; not stored here)."""
import re, sys
words = [w.strip() for w in open(sys.argv[1], encoding='utf-8') if w.strip()]
print(f'{len(words):,} word forms loaded\n')
def show(title, rx, extra=None):
    r = re.compile(rx)
    hits = [w for w in words if r.fullmatch(w) and (extra is None or extra(w))]
    print(f'{title}\n  regex {rx}  ->  {len(hits)} hits: {" ".join(hits[:60])}\n')
# Line 4+5: P-O / G?-O-D-Z-I-N-A-?-H using the letters that are certain from the Phoenician shapes
show('Line 5, nine glyphs, only dalet/zayin/yod/nun/aleph/het fixed: ?.DZINA?H (no other assumption)', r'..dzina.h')
show('Line 5 with the circle = o: ?ODZINA?H', r'.odzina.h')
# Line 3: P ? M I ? T K ?  with glyph 2 = glyph 9 (same aleph shape)
show('Line 3: P ? M I ? T K ? with letters 2 and 9 equal', r'p(.)mi.tk\1')
show('Line 3, letters 2 and 9 free', r'p.mi.tk.')
# Line 1: ? I ? I O R E K  (glyphs 2 and 4 both the two-bar yod)
show('Line 1: ?I?IOREK', r'.i.iorek')
show('Line 1: ????OREK, four distinct unknown letters', r'(.)(.)(.)(.)orek',
     lambda w: len(set(w[:4])) == 4)
# Line 2: M . E ? O D R E G O
for rx, t in [(r'e.odrego', 'Line 2 after "M.": E?ODREGO'),
              (r'me.odrego', 'Line 2 read as one word: ME?ODREGO'),
              (r'.{1,4}odrego', 'Line 2, any 1-4 letters + ODREGO'),
              (r'..od.ego', 'Line 2 with the "9" glyph free: ??OD?EGO'),
              (r'e.o.rego|e.od.ego|e.odr.go|e.odre.o', 'Line 2 with any one of D,R,G,O relaxed')]:
    show(t, rx)
