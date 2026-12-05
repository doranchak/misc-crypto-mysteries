# work/ — search scripts used during the solve

Needs `/opt/homebrew/bin/python3.11` (numpy). `common.py` loads the ciphertext, a quadgram table
(`quad_en.npy`, copied from ../../valorant-chamber-fracture-note/work/data) and the AZdecrypt English
5-gram table (unpacked on first use from `~/projects/github/azdecrypt-louiehelm/.../5-grams_english_jarlve_reddit_v1912.gz`
into `five.bin`, not committed). Run `build_f5zq.py` to make `F5zq.npy` (5-grams with Z/Q filler runs
scored like text; 47 MB, not committed).

Main steps, in the order they mattered:
- `slide*.py`, `scan*.py`, `psolve*.py`, `fast*.py`: dictionary and hill-climb key scans (showed only NAMI/TREASURES; flat IC).
- `zq.py`, `runpairs.py`: Z/Q filler → key fragments (key = C+1 in a Z run, C+10 in a Q run).
- `period_probe.py`, `anchor*.py`, `crib_exh.py`: fix filler-derived key letters, test periods / brute-force the rest
  (TERRIBLE COLD, A SINGLE TEAR, EARLY DEATH, GRAND ZOO, SHOW AND TELL).
- `pieces.py`: early piece table; the final one is ../solve.py.
- `phrase_fast.py`, `phrase_fast_tag.py`: two-word key-phrase search (Reddit word frequency list), optional tag filter.
