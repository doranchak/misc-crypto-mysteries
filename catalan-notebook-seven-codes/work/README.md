# work/

Analysis scripts for the seven-code page (r/codes l7rewf). They were run from a scratch
folder with the downloaded data in `../dl/`:

- `ca_subs.txt.gz`: OPUS OpenSubtitles v2018 Catalan monolingual text
  (https://object.pouta.csc.fi/OPUS-OpenSubtitles/v2018/mono/ca.txt.gz)
- `en_subs.txt.gz`: first 60 MB of the English file (same URL with `en`)
- `ca_50k.txt`: https://github.com/hermitdave/FrequencyWords (content/2018/ca/ca_50k.txt)

| script | what it does |
|---|---|
| `build_ngrams.py`, `build_en.py` | quadgram + word counts (`ca_stats.pkl`, `en_stats.pkl`) |
| `s7test.py` | line 7: Caesar, Atbash, QWERTY shifts |
| `monosolve.py` | line 7: monoalphabetic annealer with Catalan quadgrams |
| `vigtest.py` | line 7: Vigenère/Beaufort/variant dictionary keys + progressive shifts (found start 1, step 1) |
| `s3pat.py` | line 3: pattern search for word 2 (found VIRTUALLY) |
| `s4cc.py` | line 4: shape positions/sizes from the ink mask |
| `s5test.py`, `symsolve.py` | line 5: number-to-letter maps and a cryptogram annealer |
| `s6test.py`, `s6prog.py` | line 6: affine and progressive shifts of the C-pairs |
