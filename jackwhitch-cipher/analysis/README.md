# Analysis scripts (jackwhitch cipher)

Run order (all scripts expect to be run from one working directory; paths to `cipher.jpg` are absolute in `mask2.py` / `build_data.py`):

1. `mask2.py`  – ink mask from the photo (removes blue ruling) -> `ink2.png`
2. `prep.py`   – cleaned mask + skeleton -> `clean.png`, `skel.png`
3. `lsd.py`    – line-segment detection on the skeleton -> `lsd_segs.json`
4. `stroke_fit.py` / `dp2.py` – 14-slot lattice model; per-row Viterbi fit of glyph centres -> `fit_out4.json`
5. `ids.py`, `seq2.py`, `compare2.py`, `blocks.py`, `canon.py`, `table.py` – validation against Helpful_Loss_3739's glyph numbering, one-line-per-arm check, field tables
6. `brute2.py` … `brute6.py`, `para.py`, `cand.py` – hypothesis tests (positional numbering, bit-level numbering, linear mixing, additive structure, candidate quotes). All negative.
7. `build_data.py`, `build_report.py`, `viz_template.html`, `report_template.html` – produce `glyphs.json`, `annotated.jpg`, `index.html`, `visualizer.html`

Needs: python3 with numpy, opencv-python-headless, scikit-image (venv used for the run).
`fit_out4.json` is the final lattice fit (before the two gap repairs applied in `build_data.py`).

## Follow-up on the four leads
- `leads_followup.py` – all tests behind section 7 of the report (UL x LL rectangles, letter-assignment search for the 3x3 block using a bigram table built from Python's `pydoc_data.topics`, chain statistics, stem statistics, blank halves). Writes `leads_results.json`. Needs `glyphs.json` (path set at the top).
- `leads_common.py` – shared helpers for the exploratory scripts used before consolidation.
