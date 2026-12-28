Exploratory scripts from the first pass (2026-12-28). They expect to be run from a folder that holds
grid.txt (= ../../src/grid_transcription.txt) and consts.json (made by consts.py). Kept for the record;
work/analyze.py reproduces every number quoted in the report from src/ alone.

stats.py     digit / row / column statistics
consts.py    digits of 45 mathematical constants (mpmath) -> consts.json
match.py     each row vs every constant at offsets 0-199 (Hamming)
approx8.py   every row/column/diagonal (8 directions) vs constants
search8.py   number-search style: exact constant prefixes in 8 directions
rk.py        constants as running keys (add/sub, 4 reading orders) -> A1Z26 pair validity
rkdist.py    same, scored by digit-distribution skew, vs shuffled grids
keyrows.py   row 3 / pi row / e row / true pi, e as key rows for the other rows
period.py    periodic additive key: per-column IC for periods 1-40 vs shuffles
arith.py     row sums/differences, carry rows (row 3 as carries)
ic.py        digit and pair IC, repeated substrings
human.py     adjacent-repeat ("doubles") test for human-made random digits
pic.py       binary maps (parity, <5, primes, ...) looking for a picture
base.py      rows as base-26/27/36 numbers
morse.py     0/1/2 digits as Morse (other digits nulls)
segs.py      every A1Z26 segmentation of every row/column, dictionary-scored (found nothing new beyond row 9)
