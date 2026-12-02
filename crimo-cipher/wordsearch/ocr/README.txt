Word-search book transcription  ("Classic Word Search - Puzzle Book for Adults",
35 puzzles with answers; photos img-000..038 in ../)
=====================================================================

Output: ../grids.json  - list of 35 objects, one per puzzle:
  puzzle, image (puzzle-page photo), side (left/right page of that photo),
  solution_image (the Solutions-page photo of the same grid), page_number,
  rows (top->bottom strings, left->right), width, height,
  words (word list exactly as printed, hyphens kept), words_found,
  words_missing, uncertain_cells (none left), resolved_by_eye
  ([row, col, final, rejected-reads], 0-based), word_placements
  ({word,row,col,dir,boxed_on_solution_page[,all_occurrences]}),
  page_number_note (only where the puzzle-page number is hard to read).

Result
------
35 grids, all square: 16x16 (P1,P4,P35), 17x17 (P5,P10,P23),
18x18 (P2,P3,P12-16,P18,P22,P27-29), 19x19 (P7,P9,P17,P20,P21,P24,P26,
P30,P31,P33,P34), 20x20 (P11,P25,P32), 21x21 (P8,P19), 23x23 (P6).
12,105 cells = 12,096 letters + 9 hyphen cells.  20 words per puzzle,
700/700 list words found (all exactly; hyphenated words are printed in
the grid WITH the hyphen, e.g. TEENY-TINY, BLACK-AND-WHITE).
All 700 words also sit inside the answer boxes on the Solutions pages.
Every word runs left->right (364) or top->bottom (336); no diagonals,
no reversed words.  Filler letters (7,816 cells not used by any list
word) are uniform over A-Z (chi2 = 21.8, 25 df).

Method (run in this order; python = /opt/homebrew/bin/python3.11;
intermediate data goes to the session scratchpad named in extract.py)
-------------------------------------------------------------------
1. extract.py  - background-normalise each photo (gray / dilated+blurred
   background), threshold, connected components; grid letters are found by
   growing a deformable lattice from a seed blob (local step vectors, so the
   page curvature near the gutter is followed) -> rows x cols per grid.
   Puzzle pages img-001..018 AND solution pages img-019..036 are both
   processed (solution-page box lines removed by long-run morphology), so
   every cell is read from two independent photos.  Grid sizes agree on both
   photos for all 35 puzzles.  Each cell -> normalised 40x40 glyph
   (hysteresis threshold, local foreshortening correction).
2. tess_rows.py - Tesseract 5 --psm 7 on re-spaced rows (bootstrap labels
   only; rows with the right length).
3. knn_test.py, consensus.py (classify.py helpers) - kNN on glyph pixels,
   self-trained on cells where the two photos agree.
4. cnn.py - small CNN with augmentation, trained on the two-photo consensus,
   predictions strictly out-of-fold (5 folds by puzzle).
5. flags.py / final.py - a cell is accepted when all four reads (kNN and CNN
   on both photos) agree; the 20 cells where they did not were resolved by
   eye from side-by-side crops of both photos (manual_overrides.json).
6. wordlists.py - word lists OCR'd (Tesseract --psm 6, 3x upscale) on both
   photos; the two reads agree word-for-word for all 35 lists.
7. validate.py / check.py - 8-direction search of every list word.
8. boxes.py - checks each found word lies in boxed cells on the Solutions page.
9. build_json.py - writes ../grids.json.

Validation
----------
* 700/700 words found; 0 missing.
* Two independent photos per grid: after resolution, all 4 automatic reads
  agree on 12,085 cells; 20 resolved by eye (all clear-cut, typically a
  blurry or gutter-squeezed letter on one photo, e.g. P18 col 17).
* audit.py: the 16 least-confident cells of every letter class (425 cells,
  both photos side by side) checked by eye - all correct.
* Tesseract (an independent engine) row reads: 660 rows match exactly; all
  102 single-cell disagreements in the other length-matched rows were checked
  by eye and the transcription was right every time (Tesseract D->O etc.).
* spotcheck.py / overlay_text.py: transcription drawn over the photo for
  3 random rows of every puzzle plus all of P6 and half of P10/P18 - no error.
* Page numbers: puzzle pages are numbered 1-35 and the Solutions pages
  repeat the same numbers 1-35; P4's puzzle-page number is cut off by the
  photo edge (solution page reads 4), left-page numbers of P16/18/20/28 are
  squeezed into the gutter but readable.
* Ambiguous placements: 19 short words occur more than once (e.g. WORK also
  inside WORKABLE, palindromes LEVEL/DAD); word_placements gives the first
  occurrence plus all_occurrences.  Solution boxes are drawn per letter, so
  they cannot always tell which occurrence was intended.

Other text in the book
----------------------
img-037 (last printed page) stamp: "Made in the USA / Monee, IL /
05 July 2022", followed by a redacted barcode.  No copyright page, ISBN,
publisher or author name is visible in any photo (img-001 left page is blank;
back-cover barcode label redacted).  The cover's decorative 10x7 sample grid
(different font, partly hidden) is not one of the 35 puzzles; its bottom row
is POIUYTREWQ (keyboard row reversed).

Debug helpers: overlay.py (lattice dots), montage.py/review.py (crop
montages), pagenums.py (footer crops), analyse.py/extras.py (statistics,
unlisted dictionary words).
