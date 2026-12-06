# SleepingMonads Kryptos-inspired puzzle (r/codes 1dal8ic, repost of 1czhlst) — working notes

## Structure
- Clock numerals CXXXII LVIII CDXXXIII CCCLV CCLXV CDLXXIX LXXVII = 132 58 433 355 265 479 77, sum 1799 = length of left text.
  => left text = 7 chunks in that order; top-left list = per-chunk method notes.
- Morse: INSPIRED BY JIM SANBORNS KRYPTOS.

## Solved
1. chunk 1 (132, A/R): Atbash then reverse -> Hobbit riddle "THIS THING ALL THINGS DEVOURS ... SLAYS KING RUUINS TOWN ..." (answer TIME). Anomaly RUUINS.
4. chunk 4 (355, CTA/I): skip/decimation: P[i] = C[26 i mod 355] -> Brian Greene (Fabric of the Cosmos) "IF EVERYTHING IN THE UNIVERSE EVOLVES TOWARD INCREASING DISORDER ... PERIOOD OF SUCH LOW ENTROPY" + trailing IVRITX (Ivrit = Hebrew). Anomaly PERIOOD.
5. chunk 5 (265, C/WZ): columnar 8 cols, read order [2,5,3,7,4,6,0,1] (ranks 6,7,0,2,4,1,5,3) -> Minkowski 1908 "THE VIEWS OF SPOCE AND TIME ... HENCEFORTH MANDS SPACE BY ITSELF ...". Anomalies SPOCE, MANDS.
G. GRANDFATHER: Playfair keyword PARADOX (I/J) -> X-separated spelled numbers:
   178 81 114 119 259 111 137 93 202 42 18 287 50 62 267 50 135 58 119 95 81 178

2. chunk 2 (58, C/CNA): shift 13 in TIME-keyed alphabet (TIMEABCDFGHJK<->LNOPQRSUVWXYZ, Albam-like) ->
   CNA SI NEMO EX ME QVAERAT SCIO SI QVAERENTI EXPLIKARE VELIM NESCIO ERG (Augustine Conf. XI.14). CNA = the note's text = plaintext start.
3. chunk 3 (433, V/INTER): Quagmire III, alphabet TEMPUS, shifts 5 18 17 18 20 12 15 (key letters SONORHK) -> clean from letter 15:
   "...LACE IF AN ANSWER TO THE QUESTION WHAT IS TIME ... MODELING EVENTS". First 15 letters (IOZNTATHMEEARRN) unexplained;
   by the chunk-2/4 pattern they should begin INTER. Found by quagbrute.py (dictionary keyed alphabets x Quagmire I-III).

## Open
6. chunk 6 (479, D/SK): English letter freq -> transposition. Not single columnar 2-32, not same-key double columnar (SA), not skip.
7. chunk 7 (77, O/SU T KH R): IC 1.0.

## Round 2 (2026-12-02, with the author's new hints)
- Chunk 3 opening IOZNTATHMEEARRN = every-3rd interlace of INTER / OTHER / ZAMAN; INTER + LACE = INTERLACE (note V/INTER).
  Chunk 3 shift letters SONORHK read right-to-left = KHRONOS. Source: Adrian Bardon, A Brief History of the Philosophy of Time
  (OUP 2013) Epilogue; 2nd ed. 2024 (IA: a-brief-history-of-the-philosophy-of-time-second-edition-by-adrian-bardon) is reworded.
- Chunk 4 source is really Sean Carroll, From Eternity to Here (2010) ch. 1 (IA item carroll-sean); author recalled Greene.
  CTA = "count transposition, alphabet" (count 26).
- Chunk 5 key WZAMQATN = interlace(WAQT [Arabic, the other word beside zaman], ZMAN [Hebrew, IVRIT]); WZ = initials.
- Chunk 6 SOLVED: double columnar, encrypt SKHAILJAIAN (= interlace SHIJIAN [Mandarin] + KALA [Sanskrit]; MAND-S, SK) then WZAMQATN.
  Plaintext = Lovecraft "The Call of Cthulhu" opening; slips HHUMAN, (P)LACID, SEASOOF, WWE, SSUCH, AANEW, DDARK (extras H O W S A D).
- Chunk 7 still open. Full note: O/SU OO TA TI US KH AQ MA HI LA |R| first 6; slips "(most of them) crucial".
  Ruled out: periodic keys from clue letters/slip letters, running keys from all plaintexts + Kryptos, pair tableau combos.
- CNA/ERG (chunk 2): author says not ERGO; "look at both letter groups carefully, for a short time"; leads to TEMPUS somehow. Unread.
