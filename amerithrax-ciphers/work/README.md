# Reproducing the stroke-weight analysis

The scripts expect page images rendered from **FBI Vault, Amerithrax Part 57**
(the file the user supplied; also at <https://vault.fbi.gov/amerithrax>).
Pages 53–56 are the four letters: NY Post, Brokaw, Daschle, Leahy.

## 1. Render the pages

```sh
for p in 53 54 55 56; do
  pdftoppm -f $p -l $p -r 300 -png "Amerithrax Part 57.pdf" pg$p
done
```

That produces `pg53-53.png` … `pg56-56.png`.

## 2. Make the two working crops

`stroke_compare.py` reads two autocontrasted crops of the media letters:

```python
from PIL import Image, ImageOps
for src, out, box in [('pg54-54.png', 'crop_pg54-54.png', (0.05, 0.10, 0.98, 0.80)),
                      ('pg53-53.png', 'crop_pg53.png',    (0.05, 0.10, 0.98, 0.80))]:
    im = Image.open(src).convert('L'); w, h = im.size
    ImageOps.autocontrast(im.crop((int(w*box[0]), int(h*box[1]),
                                   int(w*box[2]), int(h*box[3])))).save(out)
```

## 3. Run

| script | needs | produces |
|---|---|---|
| `stroke_compare.py` | `crop_pg54-54.png`, `crop_pg53.png` | per-glyph z-scores for all 18 A/T glyphs in both media letters, the Brokaw-vs-Post correlation, and `stroke_data.json` |
| `allah_line_control.py` | `pg53-53.png` … `pg56-56.png` | the four-letter `ALLAH IS GREAT` control table and `allah_line.json` |
| `message_space.py` | `/usr/share/dict/words` | the enumeration of all 48,620 nine-of-eighteen selections and `space.json` |

Run everything with Python 3.11 and `numpy`, `scipy`, `pillow`:

```sh
/opt/homebrew/bin/python3.11 -I stroke_compare.py
```

## Notes on the glyph boxes

`stroke_compare.py` carries hand-checked pixel boxes for each of the 18 A and T
glyphs, taken from column-run boundaries and verified against the known text, so
every measurement is attached to a named glyph. Four touching pairs (`TH`, `TA`,
`AT`, `TO`) are split at the minimum of the column-ink profile within the middle
third of the pair. If you re-crop the pages differently the boxes will not line
up — regenerate them rather than shifting the constants blindly.
