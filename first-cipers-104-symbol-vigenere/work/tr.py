# Final transcription of the r/codes 197sp0j glyph cipher (u/GamerTheStupid, 2024-01-16).
# One token per hand-drawn glyph, '|' = single word bar, '||' = double bar (sentence end).
# Token names are ASCII labels; GLYPH below gives the look-alike character for each.
T = """
GOB LAM HASH | AQFORT TIL LAM NEQ IRONORE OO TRANS RCORN ||
TE | LT PERP BLKSUL PSI | LT PERP SULFUR LAM | TE RTACK VITR INFSM TE NEQ AIR TWO TE PERP PHSUL |
DIA ONE PERP SULFUR | TIL TE RTACK AQFORT SQD ONE RCORN | VITR VENUS0 GT OVER NITRE LAM | NOT SPHANG AQFORT TRANS |
MARS OVER VINEG TE TRANS REVE | VITR2 GOB TE BOW || GOB C PERP BLKSUL X | EPS RCORN EARTH OO EPS INF PHSUL SQD ||
TWO GOB RCORN NITRE LAM | C NEQ AQFORT | OO TRANS RCORN | AQVIT GT TRANS CEIL NITRE LAM EPS | FORALL BLKSUL GT PLUS |
RTIMES PHSUL TE VENUS0 RTIMES AQFORT | RAD GOB OVER NITRE C RAD LTIMES AQFORT PLUS LT
"""
GLYPH = {
 # row alpha (letters 1,2 of every 4)
 'C':'C (with top tick)','RAD':'☢ circle with filled trefoil','EPS':'€ / ⋲ (round E, long bar)','LAM':'Λ with ring feet',
 'DIA':'◇','SQD':'⊡','GOB':'▽ with ring corners + stem','TE':'square E with long bar (Ŧ-like)',
 'PSI':'Ѱ trident with ball tips','MARS':'♂','TRANS':'⚧','OO':'⚭','INFSM':'⚯ (small linked rings)',
 'VENUS0':'⚲','ONE':'1','PLUS':'+','LT':'<','TWO':'2','GT':'>','TIL':'~','NOT':'¬','X':'×',
 # row beta (letter 3 of every 4)
 'OVER':'⌒ arc','CEIL':'⌉','RCORN':'⌋','FORALL':'∀','REVE':'∃','SPHANG':'∢',
 'INF':'∞','RTACK':'⊣','PERP':'⊥','NEQ':'⊭','BOW':'⋈','LTIMES':'⋉','RTIMES':'⋊','HASH':'# (⌗)',
 # row gamma (letter 4 of every 4) = Unicode Alchemical Symbols
 'AIR':'\U0001F701','EARTH':'\U0001F703','AQFORT':'\U0001F705','AQVIT':'\U0001F708','VINEG':'\U0001F70B','SULFUR':'\U0001F70D',
 'PHSUL':'\U0001F70E','BLKSUL':'\U0001F70F','NITRE':'\U0001F715','VITR':'\U0001F716','VITR2':'\U0001F717','IRONORE':'\U0001F71C',
}
toks=T.split()
glyphs=[t for t in toks if t not in ('|','||')]
