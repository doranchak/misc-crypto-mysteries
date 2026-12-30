Exploration scripts (not needed to verify the solution -- see ../solve.py for that).

  make_ngram.py   build five.bin (5-gram table) used by the C/Python solvers
  mono2.c         hill-climb for injective monoalphabetic substitutions (solved Part 1 once the tokens were right)
  keyfwd.c        forward-algorithm likelihood of a digit string under a periodic Vigenere key (scores Part 2 / Part 4 keys)
  keytext.c       same, with a running key given as text
  coltrans.c, decim.c, dbl2.py   transposition searches used on Part 3 (columnar, affine decimation, spirals)
  align*.py       align the digit strings with the binary "length mask" (found the 04 token and the mask glitches)
  p4solve*.py, p4sa.py, p4variants.py   Part 4 partial decode (segmentation hill-climb / annealing; spiral variants)
  p4_tokens_hc3.txt, p4_sa_6.txt        token lists behind the Part 4 partial text shown in the report
Most scripts hard-code scratch paths from the session; adjust paths before re-running.

Added 2026-12-29 (Part 4 solved):
  blockopt.c      THE Part 4 solver. Plaintext block b = reversed-token indices 40b..40b+39 = one contiguous digit run,
                  so each block is annealed alone for every candidate run (58-80 digits) and a DP chains the runs.
                  cc -O3 -o blockopt blockopt.c -lm
                  B6=b6.bin ./blockopt p4.txt SIMPLE <keyorder 0|1> <phase> 9 20000 3 1
                  (b6.bin = AZdecrypt 6-grams_english_beijinghouse_10TB_v7.gz gunzipped, 26^6 bytes; p4.txt = the digits)
                  keyorder 1 = key counted by plaintext position (the right one), 0 = by transposed position.
  segsa.c         whole-string segmentation annealer with fixed token count: fails on the control after ~2 blocks.
  plant.py        planted-control encoder for every pipeline variant (control_plain.txt = the 360-letter control text).
  p4_runs/        outputs of the 12 variant runs; out_SIMPLE_1_0.txt is the solution (DP total 56871).
  build_report.py now also asserts that all four plaintexts re-encode before writing ../index.html.
