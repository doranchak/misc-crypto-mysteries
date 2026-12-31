# Brief: transcribe and decode coded journal pages (DOJ Epstein release)

Context: The DOJ "Epstein Files" release contains scans of a teenage victim's journal (collages + pages
written in a two-row code), with typed "translations" made by her lawyers. Content is about abuse,
forced pregnancies and a baby taken at birth: transcribe it factually, do not try to identify the
author, do not speculate about named people. Third-party names are redacted later at report
stage; for now transcribe exactly what is written.

## The code (verified on EFTA02731362 against the DOJ typed text)
Each written line is a PAIR of rows (top T, bottom B). Plaintext letters alternate T,B,T,B...
starting on T at the start of every row-pair; spaces are dropped; punctuation does NOT take a
turn - it is written in the same row as the letter before it.  Example:
  "cries. I dont understand." -> T = cis.dnudrtn   B = reIotnesad.
Writer slips happen (dropped letter, swapped rows, blots); record what is on the page.

## Tools (python: /opt/homebrew/bin/python3.11, run from this work/ folder)
- railfence.py   encode(text)->(T,B), decode(T,B)->text
- slices.py IMG OUTDIR TAG mode y0:y1 [y0:y1 ...] [--scale 2] [--x x0:x1]
      mode 'color' for coloured ink (turns ink black, fades the grey watermark), 'gray' for pencil/black
      Use scratchpad dirs for crops. Handwriting slopes, so take generous y ranges (2-3 row pairs per slice).
- check.py trans/<BATES>.txt [ref/<file>.txt]   decodes every pair and diffs against reference text
      (folds h/n, I/l/i/j, u/v, g/q which are hard to tell apart in this hand at 96 dpi; '#' = unreadable)
- Page images: `pdfimages -png <pdf> <dir>/i` gives one image per page (i-000 = page 1).

## Output files (one per scanned page that has coded rows)
trans/<BATES>.txt  e.g. trans/EFTA02731396.txt (Bates = number printed bottom-right = first Bates of the PDF + page-1)
   first line: "# <BATES> (PDF <pdfname> p.<n>), <ink colour>, <short location note e.g. 'under clipping X'>"
   then row pairs: T line, B line, blank line. Use '#' for each unreadable letter. Keep separate
   blocks on the page in reading order; if a block's position matters add a '# block: ...' comment line.
ref/<BATES>.txt  the matching typed DOJ translation text (if one exists), retyped cleanly from the
   page image where the OCR text layer is garbled by the watermark (view the typed page image).
notes/<BATES>.md  short notes: decoded text (your best reading, with spaces and punctuation restored),
   every real difference vs the DOJ translation (ignore pure h/n, I/l style glyph ambiguities),
   writer slips, anything not decodable by the rule (e.g. plain words, clippings), confidence.

Workflow that worked: view the full page once to locate the row pairs, cut 2-4 enhanced slices,
type T/B rows as you SEE them, run check.py against the DOJ text, then for every non-trivial diff
zoom in (--scale 2.5 with --x) and/or encode() plausible variants of the sentence to see which
matches the strokes. Don't trust the DOJ text over the page: the translation has errors
(e.g. it omits "then" in "and then she was right").
Keep token use moderate: crops at --scale 1.6-2.2 are usually enough; avoid re-viewing.
Final message: list of pages done, decoded text per page (short), and the discrepancy list.
