#!/usr/bin/env python3
"""Build the report for the "Zodiac" Facebook ciphers (Zodiac Killer forum, 4 Sep 2020).

Inputs : source/photo1.png (Cipher 1, "HELO ITS ME ZODIAC"), source/photo2.png (Cipher 2,
         "DEAR EDITO..."): the two photos as posted; source/Document_2020*.pdf and
         Document_2021*.pdf: doranchak's pencil worksheets from the 2020 solve.
Outputs: img/*.jpg, transcription.json, transcription.txt, index.html

Every glyph gets a box on its photo.  A line is given by a band (a centre line through the
glyph centres plus a half-height); the ink components inside the band are cut into exactly as
many glyphs as the transcription has, at the largest gaps.  Some label glyphs are boxed by hand.

Run with: /opt/homebrew/bin/python3.11 -I build_report.py          (writes everything)
          /opt/homebrew/bin/python3.11 -I build_report.py --check  (also writes 3x check images to the temp folder)
"""
import html
import json
import os
import subprocess
import sys
import tempfile

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "source")
PHOTOS = {1: "source/photo1.png", 2: "source/photo2.png"}

# --------------------------------------------------------------------------- key
# One Unicode look-alike per glyph type.  Several letters have two glyph forms.
GLYPHS = [
    # char, letter, description
    ("Ŧ", "E", "T with a second crossbar on the stem"),
    ("T", "T", "plain T"),
    ("✱", "T", "asterisk (variant of T)"),
    ("7", "A", "plain 7: top bar and stem"),
    ("⊓", "O", "7 with a short extra leg at the left end of the bar"),
    ("—", "I", "short dash"),
    ("=", "N", "equals sign"),
    ("Γ", "S", "Γ with a slanted stem"),
    ("+", "H", "plus sign"),
    ("┘", "R", "hook: a stem with a foot to the left"),
    ("⊐", "R", "bracket ] (variant of R)"),
    ("H", "D", "H"),
    ("Δ", "L", "triangle"),
    ("⬠", "U", "pentagon: U, sometimes A"),
    ("θ", "C", "circle with a bar"),
    ("⊻", "M", "V on a base line"),
    ("∠", "F", "slash with a foot"),
    ("⊟", "Y", "box with a middle bar"),
    ("Ɪ", "W", "I-beam / [ shape"),
    ("ᗡ", "G", "half-disc with the stem on its right"),
    ("ϕ", "P", "circle on a stem"),
    ("V", "B", "V"),
    ("ᚦ", "B", "flag on a stem (variant of B)"),
    ("ǂ", "V", "stem with two crossbars"),
    ("Ɛ", "V", "E-shape (variant of V)"),
    ("И", "K", "reversed N"),
    ("⊕", "Z", "small circle with a cross"),
]
KEY = {g: l for g, l, _ in GLYPHS}
PASS = set("0123456789-⌖?>")  # digits, score dash, the big crosshair sign, unreadable glyph, arrow


def decode(tokens):
    return "".join(KEY.get(c, c) for c in tokens)


# ------------------------------------------------------------------ transcription
# (id, photo, layout, glyphs, reading, note)
# layout: ("band", [(x, y), (x, y)], half_height)  centre line through the glyph centres, or
#         ("boxes", [box, ...])                      one hand-set box per glyph, or
#         ("mixed", {token_index: box}, band, h)    hand boxes for some glyphs, band for the rest
# glyphs: one character per glyph, spaces between words as written.
# reading: the letters the writer meant, glyph for glyph (same length), misspellings kept.
C1 = [
    ("c1-00", 1, ("boxes", [(0, 0, 320, 21)]), "?", "?",
     "Top line, cut off at the edge of the photo. Only the feet of about a dozen glyphs show; unreadable."),
    ("c1-01", 1, ("band", [(15, 40), (390, 18)], 9), "+ŦΔ7 —✱Γ ⊻Ŧ ⊕⊓H—7θ", "HELO ITS ME ZODIAC",
     "HELO = hello. The first three glyphs are faint (+ is a small cross, Ŧ shows only its two bars, Δ only one side). The O of HELO has no leg in the photo, so it is the A-form 7."),
    ("c1-02", 1, ("band", [(22, 74), (300, 52)], 9), "⊟7⬠ И=⊓Ɪ 7V⊓⬠T", "YOU KNOW ABOUT", "The O of YOU has no leg in the photo (A-form 7); KNOW keeps a dot of its leg."),
    ("c1-03", 1, ("band", [(18, 97), (305, 71)], 8), "┘?7H ᗡ7⊻Ŧ ⊻7⊟ VŦŦ", "R?AD GAME MAY BEE",
     "The second glyph is only a small tick at the top of the line: READ or ROAD. BEE = be."),
    ("c1-04", 1, ("band", [(25, 121), (332, 94)], 9), "θ⊓⬠ΔH И—ΔΔ Δ⊓✱Γ ∠", "COULD KILL LOTS F",
     "LOTS F = lots of (O left out)."),
    ("c1-05", 1, ("mixed", {6: (165, 121, 182, 142)}, [(25, 142), (285, 120)], 13), "Γ✱⬠ϕ—H ϕŦ⊓ϕΔŦ", "STUPID PEOPLE", ""),
    ("c1-06", 1, ("mixed", {6: (165, 141, 182, 162)}, [(25, 166), (255, 148)], 9), "— +Ŧ θ⬠HT +7ǂŦ", "I HE CUDT HAVE",
     "Probably meant I COULD HAVE. The 4th glyph of CUDT is a T (the Y-shape just above it is the stem of a P from the line above). doranchak's 2020 pencil reading was CUDA."),
    ("c1-07", 1, ("band", [(22, 187), (195, 173)], 9), "⊻7┘Ŧ T+7=", "MORE THAN", "The O of MORE is the A-form 7 (no leg)."),
    ("c1-08", 1, ("band", [(25, 212), (335, 173)], 9), "+⬠=H┘ŦH ΓΔ7ǂŦΓ", "HUNDRED SLAVES", ""),
    ("c1-09", 1, ("band", [(30, 237), (245, 213)], 9), "7┘ ⊻7ИŦ V⊓⊻V", "OR MAKE BOMB", "The O of OR is the A-form 7 (no leg)."),
    ("c1-10", 1, ("mixed", {0: (33, 255, 44, 270)}, [(28, 262), (265, 235)], 9), "VΔ⬠Γ✱ ⊓∠ V⬠Γ", "BLAST OF BUS",
     "The pentagon ⬠ stands for A in BLAST (doranchak's 2020 key says “u (sometimes a)”)."),
    ("c1-11", 1, ("mixed", {5: (184, 263, 197, 287), 6: (196, 263, 209, 287)}, [(82, 288), (262, 263)], 9), "Ɪ—T+ ✱ŦŦ=Γ", "WITH TEENS", ""),
    ("c1-12", 1, ("band", [(35, 318), (218, 296)], 9), "V⬠T — ⊓=Δ⊟", "BUT I ONLY", ""),
    ("c1-13", 1, ("band", [(110, 338), (248, 316)], 9), "θ7= +7ǂŦ", "CAN HAVE", ""),
    ("c1-14", 1, ("band", [(38, 372), (362, 324)], 10), "ΓΔ7ǂŦΓ ∠⊓┘ ⬠∠TŦ⊐", "SLAVES FOR AFTER",
     "The line climbs steeply to the right. ⬠ = A in AFTER."),
    ("c1-15", 1, ("band", [(160, 396), (268, 374)], 10), "Δ—∠Ŧ", "LIFE",
     "The F is drawn like the R-hook ┘, as in FEW in Cipher 2."),
    ("c1-L1", 1, ("band", [(305, 442), (406, 428)], 11), "И=—∠Ŧ", "KNIFE", "Label beside the large crosshair."),
    ("c1-L2", 1, ("band", [(305, 472), (374, 460)], 10), "ᗡ7⊻Ŧ", "GAME", "Label beside the large crosshair."),
    ("c1-L3", 1, ("boxes", [(5, 460, 21, 491), (30, 458, 62, 488), (65, 460, 89, 475)]), "ᗡ⬠=", "GUN",
     "Label under the small crosshair at the left; only two ends of the G's curve are left."),
    ("c1-L4", 1, ("mixed", {0: (47, 494, 61, 511)}, [(45, 498), (118, 495)], 12), "ϕΔ7⊟", "PLAY", "Label."),
    ("c1-L5", 1, ("band", [(141, 458), (145, 535)], 10), "ΓΔ7⊟", "SLAY", "Label written top to bottom."),
    ("c1-L6", 1, ("band", [(104, 553), (192, 545)], 9), "7┘⊻⊟", "ARMY", "Label."),
    ("c1-L7", 1, ("boxes", [(218, 515, 244, 562), (246, 504, 283, 557), (280, 529, 294, 537),
                            (294, 510, 325, 528), (295, 526, 312, 545)]), "44 - ⊻Ŧ", "44 - ME",
     "Under the large crosshair: 44, a dash and ME, with M and E stacked. The base of the M runs on into an arrowhead."),
    ("c1-16", 1, ("band", [(58, 598), (372, 560)], 12), "=ŦꞮ ϕΔ7= — +7ǂ7", "NEW PLAN I HAVA",
     "HAVA = have (the last glyph is the A-shape)."),
    ("c1-17", 1, ("band", [(145, 623), (330, 597)], 9), "И—ΔΔ Γ⊓⊻Ŧ", "KILL SOME", ""),
    ("c1-18", 1, ("mixed", {2: (201, 629, 214, 654), 3: (214, 630, 226, 653)}, [(160, 649), (365, 624)], 9), "=ŦǂŦ┘ θ7Tθ+", "NEVER CATCH", ""),
    ("c1-19", 1, ("band", [(120, 677), (300, 655)], 9), "⊻⬠ΓT ИΔΔ", "MUST KLL", "KLL = kill (I left out)."),
    ("c1-20", 1, ("band", [(165, 700), (278, 688)], 11), "Ŧ⊻⊻7", "EMMA", "A first name."),
    ("c1-21", 1, ("band", [(145, 842), (325, 822)], 12), "⊕⊓H—⬠θ", "ZODIAC",
     "Signature, under a mountain drawing with crosshairs. ⬠ = A here."),
    ("c1-22", 1, ("mixed", {0: (214, 850, 305, 941), 1: (304, 886, 325, 898), 2: (338, 853, 373, 916),
                            3: (379, 859, 411, 918), 4: (410, 876, 437, 906)},
                  [(440, 891), (585, 885)], 16), "⌖ - 44 + ᗡ⬠ŦΓΓ", "⌖ - 44 + GUESS",
     "Crosshair sign, then “– 44 + GUESS”: a score in the style of the real Zodiac's “Me – 37, SFPD – 0”. The + is the H glyph used as a plus sign."),
    ("c1-23", 1, ("band", [(440, 932), (600, 930)], 18), "θ⊓ϕΓ - 0", "COPS - 0",
     "The other half of the score: COPS – 0. A crosshair hangs below the signature line."),
]

C2 = [
    ("c2-01", 2, ("band", [(40, 27), (292, 26)], 9), "HŦ7┘ ŦH—✱⊓", "DEAR EDITO",
     "The R of EDITOR is not written."),
    ("c2-02", 2, ("band", [(44, 57), (375, 52)], 10), "T—Γ ⊕⊓H—7θ 7ᗡ7—=", "TIS ZODIAC AGAIN",
     "The first word has faded: a stem with a blob on top (T), a dot (the dash, I) and a slash (Γ, S). ’TIS fits the strokes in that order. doranchak's 2020 worksheet read RS (EDITO-RS split over the line break, as CONNE-CTIONS is); ITS is a third possibility."),
    ("c2-03", 2, ("band", [(38, 92), (310, 80)], 9), "— Ɪ7=T T⊓ Δ—ƐŦ", "I WANT TO LIVE",
     "The I is a faint dash low on the line. V is the E-shaped form."),
    ("c2-04", 2, ("band", [(130, 120), (425, 108)], 10), "∠⊓⊐ +⬠=H⊐Ŧ⊓H", "FOR HUNDREAD",
     "HUNDREAD = hundred. Its A is a blot; doranchak's 2020 transcription took it for the O-form ⊓, so the raw key gives HUNDREOD."),
    ("c2-05", 2, ("band", [(40, 149), (425, 134)], 10), "⊟Ŧ7┘Γ θ7⬠ΓŦ — Ɪ7=T", "YEARS CAUSE I WANT", ""),
    ("c2-06", 2, ("band", [(72, 174), (305, 164)], 8), "⊻⊓⊐Ŧ ΓΔƐŦΓ", "MORE SLVES",
     "SLVES = slaves (A left out; Cipher 1 spells it SLAVES)."),
    ("c2-07", 2, ("band", [(66, 197), (325, 185)], 8), "Ɪ7=T θ7Tθ+ ⊻Ŧ", "WONT CATCH ME",
     "Written with the A-form 7, so it literally says WANT CATCH ME. The sense is surely won't."),
    ("c2-08", 2, ("band", [(112, 228), (282, 216)], 9), "∠⬠==⊟", "FUNNY", ""),
    ("c2-09", 2, ("band", [(90, 253), (332, 229)], 10), "Ɪ7=✱ ⊻⊓⊐Ŧ", "WANT MORE", "T is the asterisk form."),
    ("c2-10", 2, ("band", [(125, 282), (345, 266)], 8), "Ɪ7—T ∠ŦꞮ", "WAIT FEW",
     "The F of FEW is drawn almost like the R-hook ┘."),
    ("c2-11", 2, ("band", [(132, 306), (285, 298)], 8), "⊻⊓=TΓ", "MONTS", "MONTS = months."),
    ("c2-12", 2, ("band", [(105, 333), (318, 318)], 8), "7=H — И—ΔΔ", "AND I KILL", ""),
    ("c2-13", 2, ("band", [(105, 372), (372, 346)], 9), "Γ⊻⊓Ŧ TŦŦ=Γ", "SMOE TEENS", "SMOE = some."),
    ("c2-14", 2, ("band", [(108, 392), (318, 383)], 12), "ϕ—ᗡΓ Δ⊓⊓И", "PIGS LOOK", ""),
    ("c2-15", 2, ("band", [(127, 432), (298, 418)], 9), "∠⊓⊐ ⊻Ŧ", "FOR ME", ""),
    ("c2-16", 2, ("band", [(148, 460), (268, 453)], 12), "⊕Ŧ⊐⊓", "ZERO", ""),
    ("c2-17", 2, ("band", [(122, 498), (298, 486)], 9), "┘ŦΓ7Δ✱Γ", "RESALTS",
     "RESALTS = results (the U is written as A)."),
    ("c2-18", 2, ("mixed", {6: (251, 508, 269, 529), 7: (268, 506, 290, 531)}, [(85, 528), (398, 503)], 10), "7ᚦ⊓⬠T ⊻⊟θ⊓==Ŧ", "ABOUT MYCONNE",
     "B is the flag form. No gap between MY and CONNE. CONNE- / -CTIONS is CONNECTIONS split over two lines."),
    ("c2-19", 2, ("band", [(85, 568), (360, 552)], 9), "θT—⊓=Γ Ɪ—T+", "CTIONS WITH", ""),
    ("c2-20", 2, ("band", [(80, 602), (350, 588)], 9), "⊐ŦT⊐Ŧ H⊓⊓┘", "RETRE DOOR",
     "RETRE is unexplained: the five glyphs are clear (R E T R E). Possibly a misspelt RETREAT or RETRO, or a name."),
    ("c2-21", 2, ("band", [(210, 627), (330, 617)], 12), "T┘⬠Ŧ", "TRUE", ""),
    ("c2-F", 2, ("boxes", [(185, 784, 212, 824), (212, 752, 302, 905), (301, 805, 326, 814),
                           (333, 765, 364, 830), (380, 766, 412, 824), (418, 789, 454, 804)]),
     "0 ⌖ - 44 >", "0 ⌖ - 44 >",
     "Drawn, not enciphered: a stick figure whose head is the crosshair, with 0 on one side and –44 and an arrowhead on the other."),
]

ORDER = "Cipher 1 (photo 1) and Cipher 2 (photo 2), in the order they were posted."


# ------------------------------------------------------------------ segmentation
def ink_components(path, thr=150):
    im = np.asarray(Image.open(os.path.join(HERE, path)).convert("L")).astype(int)
    ink = im < thr
    lab, n = ndi.label(ink, structure=np.ones((3, 3)))
    objs = ndi.find_objects(lab)
    sizes = ndi.sum(ink, lab, range(1, n + 1))
    out = []
    for i, s in enumerate(objs):
        if sizes[i] < 2:
            continue
        out.append((s[1].start, s[0].start, s[1].stop, s[0].stop, int(sizes[i])))
    return out


# plausible glyph widths (photo pixels) for the segmenter: (narrowest, widest)
WIDTH = {"—": (1, 18), "?": (1, 30), "7": (2, 18), "⊓": (2, 19), "T": (2, 24), "┘": (2, 30), "⊐": (2, 30),
         "Γ": (1, 30), "+": (1, 28), "⬠": (12, 38), "=": (8, 28), "θ": (9, 30), "✱": (8, 30), "H": (6, 22),
         "Ŧ": (4, 24), "⊻": (8, 26), "⊟": (8, 22), "Ɪ": (5, 24), "И": (4, 18), "V": (3, 16), "ǂ": (4, 16),
         "Ɛ": (6, 18), "∠": (6, 22), "⊕": (8, 24), "ϕ": (6, 18), "ᗡ": (5, 20), "Δ": (8, 26), "ᚦ": (5, 16),
         "4": (15, 40), "0": (8, 30), "-": (5, 25)}


def band_glyphs(comps, pts, h, toks, maxdim=48, skip=()):
    """Cut the ink inside a band into one box per token, ordered along the band.

    Components are first grouped where they overlap along the band.  A small dynamic programme then
    splits the groups into len(toks) runs: it rewards wide gaps at the cuts, penalises runs that are
    too narrow or too wide for their glyph, and may drop stray specks."""
    (ax, ay), (bx, by) = pts
    L = max(1e-6, ((bx - ax) ** 2 + (by - ay) ** 2) ** 0.5)
    ux, uy = (bx - ax) / L, (by - ay) / L
    sel = []
    for x0, y0, x1, y1, sz in comps:
        if x1 - x0 > maxdim or y1 - y0 > maxdim:
            continue
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        if any(a <= cx <= c and b <= cy <= d for a, b, c, d in skip):
            continue
        t = (cx - ax) * ux + (cy - ay) * uy
        d = abs(-(cx - ax) * uy + (cy - ay) * ux)
        if -10 <= t <= L + 10 and d <= h:
            hw = (x1 - x0) / 2 * abs(ux) + (y1 - y0) / 2 * abs(uy)   # half extent along the band
            sel.append([t - hw, t + hw, [(x0, y0, x1, y1)], sz])
    n = len(toks)
    if len(sel) < n:
        return None, len(sel)
    sel.sort(key=lambda s: s[0])
    groups = []
    for s in sel:
        if groups and s[0] < groups[-1][1] - 0.6 * min(s[1] - s[0], groups[-1][1] - groups[-1][0]):
            g = groups[-1]
            g[1] = max(g[1], s[1]); g[2] += s[2]; g[3] += s[3]
        else:
            groups.append(s)
    m = len(groups)
    reach = [max(g[1] for g in groups[:i + 1]) for i in range(m)]     # furthest extent so far
    NEG = -1e9
    dp = [[NEG] * (n + 1) for _ in range(m + 1)]
    back = [[None] * (n + 1) for _ in range(m + 1)]
    dp[0][0] = 0.0
    for p in range(m + 1):
        for j in range(n + 1):
            v = dp[p][j]
            if v == NEG or p == m:
                continue
            if groups[p][3] < 8 and v - 2 > dp[p + 1][j]:          # drop a speck
                dp[p + 1][j] = v - 2; back[p + 1][j] = ("skip", p, j)
            if j == n:
                continue
            lo, hi = WIDTH.get(toks[j], (5, 24))
            gap = groups[p][0] - reach[p - 1] if p > 0 and j > 0 else 0
            for q in range(p + 1, m + 1):
                w = max(g[1] for g in groups[p:q]) - groups[p][0]
                pen = 3 * (lo - w) if w < lo else 3 * (w - hi) if w > hi else 0
                if sum(g[3] for g in groups[p:q]) < 8:
                    pen += 6                                        # a glyph made of specks only
                sc = v + gap - pen - (0.5 if q - p > 1 else 0)
                if sc > dp[q][j + 1]:
                    dp[q][j + 1] = sc; back[q][j + 1] = ("take", p, j)
    if dp[m][n] == NEG:
        return None, m
    runs, q, j = [], m, n
    while q > 0 or j > 0:
        kind, p, pj = back[q][j]
        if kind == "take":
            runs.append(groups[p:q])
        q, j = p, pj
    runs.reverse()
    boxes = []
    for run in runs:
        bs = [b for g in run for b in g[2]]
        boxes.append((min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs)))
    return boxes, m


def layout_boxes(comps, layout, toks):
    n = len(toks)
    kind = layout[0]
    if kind == "boxes":
        return list(layout[1])
    if kind == "band":
        boxes, got = band_glyphs(comps, layout[1], layout[2], toks)
        if boxes is None:
            raise ValueError(f"band holds only {got} pieces for {n} glyphs")
        return boxes
    if kind == "mixed":
        fixed, pts, h = layout[1], layout[2], layout[3]
        rest = [c for i, c in enumerate(toks) if i not in fixed]
        boxes, got = band_glyphs(comps, pts, h, rest, skip=list(fixed.values()))
        if boxes is None:
            raise ValueError(f"band holds only {got} pieces for {len(rest)} glyphs")
        out, it = [], iter(boxes)
        for i in range(n):
            out.append(fixed[i] if i in fixed else next(it))
        return out
    raise ValueError(kind)


# ------------------------------------------------------------------ images
def jpg(img, path, w=None, q=86):
    if w and img.width > w:
        img = img.resize((w, round(img.height * w / img.width)), Image.LANCZOS)
    img.convert("RGB").save(path, quality=q)


def render_pdf_page(pdf, page, dpi=110):
    out = os.path.join(tempfile.gettempdir(), f"zcc_{os.getpid()}_{page}")
    subprocess.run(["pdftoppm", "-r", str(dpi), "-f", str(page), "-l", str(page), "-png", "-singlefile",
                    pdf, out], check=True)
    im = Image.open(out + ".png")
    im.load()
    os.remove(out + ".png")
    return im


def write_images():
    d = os.path.join(HERE, "img")
    os.makedirs(d, exist_ok=True)
    p20 = os.path.join(SRC, "Document_20200904_0001.pdf")
    p21 = os.path.join(SRC, "Document_20210318_0001.pdf")
    for pg in (1, 2, 3):
        jpg(render_pdf_page(p20, pg), os.path.join(d, f"worksheet2020-{pg}.jpg"), 900)
    im = render_pdf_page(p21, 3, 150)
    jpg(im, os.path.join(d, "worksheet2021-labels.jpg"), 900)
    shot = Image.open(os.path.join(SRC, "forum-reply-screenshot.png"))
    jpg(shot, os.path.join(d, "forum-reply.jpg"), 1300)


def write_check(lines):
    """Large images with every box and its glyph's letter, for eyeballing the alignment."""
    d = os.path.join(tempfile.gettempdir(), "zodiac-copycat-check")
    os.makedirs(d, exist_ok=True)
    for ph, path in PHOTOS.items():
        im = Image.open(os.path.join(HERE, path)).convert("RGB")
        s = 3
        im = im.resize((im.width * s, im.height * s), Image.NEAREST)
        dr = ImageDraw.Draw(im)
        for ln in lines:
            if ln["photo"] != ph:
                continue
            toks = [c for c in ln["glyphs"] if c != " "]
            rd = [c for c in ln["reading"] if c != " "]
            for k, (b, g, r) in enumerate(zip(ln["boxes"], toks, rd)):
                col = (220, 0, 0) if k % 2 else (0, 90, 220)
                dr.rectangle([b[0] * s, b[1] * s, b[2] * s, b[3] * s], outline=col, width=2)
                dr.text((b[0] * s + 2, b[3] * s + 1), r, fill=col)
            b0 = ln["boxes"][0]
            dr.text((max(0, b0[0] * s - 40), b0[1] * s), ln["id"][3:], fill=(0, 140, 0))
        im.save(os.path.join(d, f"check{ph}.png"))


# ------------------------------------------------------------------ main
def main():
    check = "--check" in sys.argv
    comps = {ph: ink_components(p) for ph, p in PHOTOS.items()}
    sizes = {ph: Image.open(os.path.join(HERE, p)).size for ph, p in PHOTOS.items()}
    lines, bad = [], []
    for cipher, rows in ((1, C1), (2, C2)):
        for lid, ph, layout, g, r, note in rows:
            toks = [c for c in g if c != " "]
            try:
                boxes = layout_boxes(comps[ph], layout, toks)
            except ValueError as e:
                bad.append((lid, str(e)))
                boxes = []
            if len(g) != len(r) or len(g.split(" ")) != len(r.split(" ")):
                bad.append((lid, "glyphs/reading misaligned"))
            unknown = [c for c in g if c != " " and c not in KEY and c not in PASS]
            if unknown:
                bad.append((lid, f"unknown glyphs {unknown}"))
            lines.append(dict(id=lid, cipher=cipher, photo=ph, glyphs=g, decoded=decode(g), reading=r,
                              note=note, boxes=[[int(v) for v in b] for b in boxes]))
    if bad:
        for b in bad:
            print("PROBLEM", *b)
        sys.exit(1)
    if check:
        write_check(lines)
        print("check images written to", os.path.join(tempfile.gettempdir(), "zodiac-copycat-check"))
    write_images()

    counts = {}
    for ln in lines:
        for c in ln["glyphs"]:
            if c in KEY:
                counts[c] = counts.get(c, 0) + 1

    tx = dict(
        source=("Two photos posted by “Just Human” on the Zodiac Killer forum (tapatalk.com/groups/zodiackillerfr, "
                "thread “New codes”, post p157127), 4 September 2020; saved in the Evernote note "
                "“Strange ciphers on facebook (coded threat)”."),
        order=ORDER,
        photos=[dict(photo=ph, file=PHOTOS[ph], width=sizes[ph][0], height=sizes[ph][1]) for ph in PHOTOS],
        glyphs=[dict(glyph=g, letter=l, description=d, count=counts.get(g, 0)) for g, l, d in GLYPHS],
        passthrough={"0-9": "digits as written", "-": "score dash", "⌖": "large Zodiac crosshair sign",
                     "?": "unreadable glyph", ">": "arrowhead"},
        lines=[{k: ln[k] for k in ("id", "cipher", "photo", "glyphs", "decoded", "reading", "note", "boxes")}
               for ln in lines],
    )
    with open(os.path.join(HERE, "transcription.json"), "w", encoding="utf-8") as f:
        json.dump(tx, f, ensure_ascii=False, indent=1)
    with open(os.path.join(HERE, "transcription.txt"), "w", encoding="utf-8") as f:
        f.write("# Zodiac copycat ciphers (Facebook, 2020): one line per written line\n")
        f.write("# id <TAB> glyphs <TAB> reading; one character per glyph; key in transcription.json; ? = unreadable\n")
        for ln in lines:
            f.write(f"{ln['id']}\t{ln['glyphs']}\t{ln['reading']}\n")

    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    out = tpl.replace("/*DATA*/null", json.dumps(tx, ensure_ascii=False, separators=(",", ":")))
    out = out.replace("<!--KEYROWS-->", key_rows(counts))
    with open(os.path.join(HERE, "index.html"), "w", encoding="utf-8") as f:
        f.write(out)
    ntok = sum(counts.values())
    print(f"{len(lines)} lines; cipher glyphs: {ntok}; wrote index.html")


def key_rows(counts):
    by_letter = {}
    for g, l, d in GLYPHS:
        by_letter.setdefault(l, []).append((g, d))
    rows = []
    for l in sorted(by_letter):
        forms = "; ".join(
            f'<span class="gl">{html.escape(g)}</span> {html.escape(d)} <span class="ct">×{counts.get(g, 0)}</span>'
            for g, d in by_letter[l])
        rows.append(f"<tr><th>{l}</th><td>{forms}</td></tr>")
    rows.append('<tr><th>J Q X</th><td>not used (the 2020 pencil key leaves them blank)</td></tr>')
    return "\n".join(rows)


if __name__ == "__main__":
    main()
