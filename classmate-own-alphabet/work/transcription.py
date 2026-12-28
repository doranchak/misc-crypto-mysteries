"""Glyph-level transcription of the whiteboard (my reading, 2026-12-23).
Each line: list of words; each word = (glyph codes, plaintext reading).
Glyph codes are defined in GLYPHS (shape description -> letter)."""
GLYPHS = {
 'A':  ('A', 'short stroke + long stroke hooked at the foot (like katakana ri)'),
 'B':  ('B', 'tick + vertical + small curve on the right'),
 'C':  ('C', 'corner bracket (top bar + left side) with a tick inside'),
 'D':  ('D', 'cross with two feet (like katakana ho)'),
 'E':  ('E', 'backslash with an underline and a small tick'),
 'E2': ('E', 'backslash with an underline and a short vertical (variant)'),
 'F':  ('F', 'broken vertical with a small curve or tick'),
 'G':  ('G', 'two parallel slashes and a short vertical'),
 'H':  ('H', 'vertical with a foot to the lower left, plus a tick'),
 'I':  ('I', 'tick + slash crossing a vertical'),
 'K':  ('K', 'top bar on two verticals (like a small pi)'),
 'L':  ('L', 'vertical with two short strokes at the top right'),
 'L2': ('L', 'vertical with one slash at the top right (variant)'),
 'M':  ('M', 'two bars joined by a vertical right of centre'),
 'N':  ('N', 'two bars joined by a vertical left of centre'),
 'N2': ('N', 'square bracket (variant)'),
 'O':  ('O', 'vertical + small curve on the right'),
 'O2': ('O', 'two curves (( (variant)'),
 'R':  ('R', 'two bars joined on the right (like katakana ko)'),
 'S':  ('S', 'cross with a slash (like katakana na)'),
 'T':  ('T', 'slash + vertical'),
 'U':  ('U', 'two verticals on a base (|_| drawn in pieces)'),
 'V':  ('V', 'vertical + L'),
 'W':  ('W', 'vertical + square bracket'),
 'X':  ('X', 'X-cross + vertical'),
 'Y':  ('Y', 'vertical with a tick at the top left and a foot to the right'),
 'q?': ('?', 'plain corner bracket (no tick) - unresolved, maybe an N variant'),
 'j?': ('?', 'vertical with a foot to the left, no tick - unresolved'),
 '1':  ('1', 'vertical with a flag (one tick)'),
 '3':  ('3', 'vertical with two ticks (tally, 3 strokes)'),
 '4':  ('4', 'vertical with three ticks (tally ||||)'),
 '5':  ('5', 'tally ||||, crossed by a bar'),
 '6':  ('6', 'crossed tally with four ticks (6? uncertain)'),
 '.':  ('.', 'triangle: full stop or comma'),
 '"':  ('"', 'small circle: quotation mark'),
 '…':  ('…', 'three dots'),
 '*':  ('*', 'diamond bullet with a dot'),
}
def W(codes, read, note=''):
    return {'g': codes.split(), 'p': read, 'n': note}
LINES = [
 ('H1', 'Heading', [W('L A N C E .', 'LANCE.', 'first glyph |// is an L variant; heading = a name or title')]),
 ('L01', 'Line 1', [W('*','•'), W('T H E','THE'), W('F 1 4','F-14','digits: flag 1 and tally 4'), W('U S E E2 S','USES','one E-shape too many'),
         W('A q?','AN?','second glyph is a plain corner (unresolved)'), W('A I M 5 4 .','AIM-54.','tally digits 5 and 4')]),
 ('L02', 'Line 2', [W('T H E','THE'), W('A I M 5 4','AIM-54'), W('U S E S','USES'), W('T H E','THE'), W('R A D A R','RADAR')]),
 ('L03', 'Line 3', [W('O N','ON'), W('T H E','THE'), W('T O M C A T .','TOMCAT,'), W('B U T','BUT'), W('T H E','THE'),
         W('D','D…?','single glyph, wide gap after it'), W('V E R','?VER','glyphs D + V E R; meaning unclear (DUER/DVER?)')]),
 ('L04', 'Line 4', [W('H A S','HAS'), W('I T S','ITS'), W('O2 U N2','OWN','middle glyph is the U shape'), W('R A D A R .','RADAR.'),
         W('A T','AT'), W('F I R S T .','FIRST,')]),
 ('L05', 'Line 5', [W('I T','IT'), W('W I L2','WIL(L)'), W('U E E','USE?','written U-E-E'), W('T H E','THE'),
         W('A I R C R A F T S','AIRCRAFT(\')S'), W('R A D A R .','RADAR,')]),
 ('L06', 'Line 6', [W('T H I S','THIS'), W('I S','IS'), W('C A L2 L2 E D','CALLED'), W('A N','AN'), W('F O X 3 .','FOX 3.','brevity code for an active-radar missile shot'),
         W('T H E','THE'), W('G I D E2 N2 C','GIDENC (guidance)'), W('W O2 R K S','WORKS')]),
 ('L07', 'Line 7', [W('A S','AS'), W('F A L L O W S .','FALLOWS (follows).'), W('T H E','THE'), W('A I R C R A F T S','AIRCRAFT(\')S'),
         W('R A D A R','RADAR'), W('q?','?','plain corner bracket again'), W('L2 O2 C K j?','LOCK(S?)'), W('O2 N .','ON.')]),
 ('L08', 'Line 8', [W('W H E N','WHEN'), W('" C L O2 S E " .','"CLOSE",'), W('I T','IT'), W('W I L L','WILL'), W('C O2 M E','COME'),
         W('O2 F F','OFF'), W('T H E','THE'), W('R A L E .','RALE (rail).')]),
 ('L09', 'Line 9', [W('A F T E','AFTE(R)'), W('I T','IT'), W('F A L L S','FALLS'), W('F O2 R E','FORE (for)'), W('O2 N2 E','ONE'),
         W('S E C O2 N T .','SECONT (second),'), W('T H E','THE'), W('B O2 S T E R','BOSTER (booster)'), W('W I L L','WILL'), W('K I C K','KICK')]),
 ('L10', 'Line 10', [W('O2 N .','ON.'), W('T H E','THE'), W('B O2 S T E R','BOSTER (booster)'), W('W I L L','WILL')]),
 ('L11', 'Line 11', [W('S T A Y','STAY'), W('O2 N','ON'), W('F O2 R','FOR'), W('A','A'), W('M I N .','MIN.')]),
 ('H2', 'Heading 2', [W('G I D A N C','GIDANC (guidance)')]),
 ('L12', 'Line 12', [W('T H E','THE'), W('M I S S E L','MISSEL (missile)'), W('W I L L','WILL'), W('T R A C K','TRACK'), W('O2 V E R','OVER'), W('T I M E .','TIME.')]),
 ('L13', 'Line 13', [W('W H E N','WHEN'), W('I T','IT'), W('G E T S','GETS'), W('T O2','TO'), W('6 K M .','6 KM,','6 uses an unusual tally sign'), W('T H E','THE'),
         W('M I S S L S …','MISSLS (missiles)…')]),
]
if __name__ == '__main__':
    import json, collections
    json.dump({'glyphs': GLYPHS, 'lines': LINES}, open('results/transcription.json', 'w'), ensure_ascii=False, indent=0)
    cnt = collections.Counter(g for _, _, ws in LINES for w in ws for g in w['g'])
    print(sum(cnt.values()), 'glyph tokens,', len(cnt), 'distinct codes')
    print(' '.join(f'{k}:{v}' for k, v in cnt.most_common()))
    for k, lab, ws in LINES: print(k, ' '.join(w['p'] for w in ws))
