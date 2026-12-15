"""Glyph-by-glyph transcription of the Somerton Man / Tamam Shud code page.

Boxes are (x0, y0, x1, y1) in pixels of img/SomertonManCode_commons.jpg (1802x1440,
the 400-dpi police/Advertiser photograph on Wikimedia Commons).  Each glyph has a
default reading, a list of alternative readings and a note on what the image shows.

Run:  python3 glyphs.py   -> writes ../results/glyphs.json and ../img/annotated.png
"""
import json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))

# line, reading, alternatives, box, note
G = [
 # ---- line 1 ----------------------------------------------------------------
 (1, 'M', ['W'], (68, 84, 200, 296), "First glyph, separated from the rest of the line by a wide gap. Two full-height legs; the middle stroke leaves the left leg about half-way down, rises to a small hump, dips to a V at mid-height and climbs to the top of the right leg, which then runs down to the baseline. The full-height legs and the mid-height V are M features, but the hump is not seen in any undisputed M (lines 4 and 5), so at small scale the glyph looks like a W. Wikipedia/Rehling read W; 1949 police, the Adelaide News, Abbott's project pages, Pelling and Schmeh read M. Retouched with the same beaded stroke as the rest of lines 1-2."),
 (1, 'R', [], (292, 88, 388, 248), "Clear R."),
 (1, 'G', [], (422, 92, 512, 222), "Clear G (closed spur)."),
 (1, 'O', [], (560, 100, 650, 222), "Oval O."),
 (1, 'A', [], (692, 98, 785, 236), "A."),
 (1, 'B', [], (826, 98, 905, 232), "Clear B. The 27 Aug 1949 Adelaide News printed the line as MRGOADABD, with D in this position; the photograph shows B, so that was a typesetting slip."),
 (1, 'A', [], (938, 112, 1000, 260), "A."),
 (1, 'B', [], (1040, 104, 1130, 250), "B."),
 (1, 'D', [], (1154, 116, 1326, 262), "Large D."),
 # ---- line 2 (struck through) ------------------------------------------------
 (2, 'M', ['W'], (58, 306, 170, 412), "Small, lower-case-sized M sitting on the strike line; vertex points down. Wikipedia notes it differs from the line-1 initial."),
 (2, 'L', [], (276, 296, 356, 412), "L with curved foot."),
 (2, 'I', [], (432, 290, 474, 430), "I."),
 (2, 'A', [], (526, 288, 656, 432), "A."),
 (2, 'O', [], (690, 290, 764, 404), "O."),
 (2, 'I', ['L'], (826, 292, 860, 396), "Short upright that meets the strike-through; often misread as L because the strike line runs out from its foot (Wikipedia note)."),
 # ---- line 3 -------------------------------------------------------------------
 (3, 'M', ['W', 'N'], (84, 436, 190, 590), "Initial of line 3: two legs plus a V from the top of the left leg down to mid-height and back up; strokes overlap as if corrected/retraced. Read M by police/Pelling/Abbott projects, W by Wikipedia/Rehling; the overlap makes a reading as N (with a second stroke) conceivable."),
 (3, 'T', [], (188, 430, 312, 590), "T with long slanted bar."),
 (3, 'B', [], (312, 436, 384, 582), "B."),
 (3, 'I', [], (432, 468, 468, 572), "I."),
 (3, 'M', [], (498, 448, 592, 572), "Smaller M."),
 (3, 'P', ['D'], (630, 430, 748, 596), "P with an extra short stroke inside the bowl."),
 (3, 'A', [], (752, 420, 826, 576), "A."),
 (3, 'N', [], (846, 416, 926, 542), "N."),
 (3, 'E', [], (938, 400, 1016, 526), "E."),
 (3, 'T', [], (1014, 356, 1112, 528), "T whose bar runs into the bowl of the final P."),
 (3, '.', [], (1130, 510, 1152, 534), "A clear dot between T and P (pen rest or full stop)."),
 (3, 'P', ['D'], (1164, 360, 1328, 538), "Large P whose bowl sweeps back over the T."),
 # ---- marks --------------------------------------------------------------------
 (0, 'x', [], (628, 706, 742, 828), "Small x on top of two long, nearly parallel strokes that run right from above the O of line 4 to x~1270; their meaning is unknown (cancellation of 'O AIAQ'? insertion mark? underline of an erased line?)."),
 # ---- line 4 -------------------------------------------------------------------
 (4, 'M', [], (34, 836, 188, 1018), "Clear M (reference shape)."),
 (4, 'L', [], (198, 858, 316, 1028), "L with curved foot."),
 (4, 'I', [], (334, 836, 388, 1036), "I."),
 (4, 'A', [], (398, 842, 498, 1020), "A."),
 (4, 'B', [], (504, 844, 596, 1020), "B."),
 (4, 'O', [], (658, 816, 736, 966), "O directly under the x; a gap follows (the line is often printed MLIABO AIAQC)."),
 (4, 'A', [], (856, 800, 950, 968), "A."),
 (4, 'I', [], (998, 804, 1036, 952), "I."),
 (4, 'A', [], (1082, 800, 1162, 956), "A."),
 (4, 'Q', [], (1192, 750, 1306, 922), "Q with a long tail (the glyph Gordon Cramer claimed held 'microwriting'; shown by Pelling to be JPEG/contrast artefact)."),
 (4, 'C', [], (1354, 734, 1412, 860), "Small raised C."),
 # ---- line 5 -------------------------------------------------------------------
 (5, 'I', ['V', 'II', '11'], (50, 1062, 130, 1272), "Thick doubled vertical (two parallel strokes); read I, sometimes V (Abbott 2009 error bar) or II."),
 (5, 'T', [], (190, 1064, 326, 1276), "T."),
 (5, 'T', [], (306, 1020, 480, 1284), "T."),
 (5, 'M', [], (454, 1046, 640, 1284), "Clear M."),
 (5, 'T', ['1'], (668, 1016, 784, 1240), "T with a short left-hanging bar, 1-like."),
 (5, 'S', [], (776, 1010, 886, 1216), "S."),
 (5, 'A', [], (922, 988, 1052, 1162), "A."),
 (5, 'M', [], (1036, 1004, 1190, 1178), "M."),
 (5, 'S', ['9', 'g'], (1186, 1018, 1298, 1166), "S with a closed upper loop and a stroke across, unlike the other S (Abbott 2009: 'an S with a line through the middle')."),
 (5, 'T', [], (1300, 1030, 1396, 1136), "T."),
 (5, 'G', ['C'], (1394, 1000, 1462, 1146), "G whose spur is the extended cross-bar of the following A; Abbott 2009 allowed C."),
 (5, 'A', [], (1462, 966, 1562, 1152), "A, crossed by the bar from the G."),
 (5, 'B', ['R'], (1562, 964, 1738, 1230), "Final B (or R) whose lower stroke turns into a long swash back under G-A; Pelling read an 'underlined R'."),
 # ---- marks --------------------------------------------------------------------
 (0, '_', [], (652, 1294, 1646, 1432), "Long horizontal stroke under line 5 with two small hooks/arrows at its left end; part of the retouching or an underline."),
]

def as_dicts():
    out = []
    for i, (ln, r, alts, box, note) in enumerate(G):
        out.append(dict(id=i, line=ln, read=r, alts=alts, box=list(box), note=note))
    return out

def lines(variant=None):
    """Return the 4 live lines (1,3,4,5) and the struck line 2 as strings."""
    d = {}
    for g in as_dicts():
        if g['line'] and g['read'] not in '.':
            d.setdefault(g['line'], []).append(g['read'])
    return {k: ''.join(v) for k, v in d.items()}

if __name__ == '__main__':
    gl = as_dicts()
    os.makedirs(os.path.join(HERE, '..', 'results'), exist_ok=True)
    json.dump(gl, open(os.path.join(HERE, '..', 'results', 'glyphs.json'), 'w'), indent=1)
    print(lines())
    if len(sys.argv) > 1 and sys.argv[1] == 'draw':
        from PIL import Image, ImageDraw, ImageFont
        im = Image.open(os.path.join(HERE, '..', 'img', 'SomertonManCode_commons.jpg')).convert('RGB')
        dr = ImageDraw.Draw(im)
        try:
            f = ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf', 34)
        except Exception:
            f = None
        for g in gl:
            x0, y0, x1, y1 = g['box']
            col = (220, 40, 40) if g['alts'] else (30, 120, 220)
            dr.rectangle((x0, y0, x1, y1), outline=col, width=4)
            lab = g['read'] + ('/' + '/'.join(g['alts']) if g['alts'] else '')
            dr.text((x0 + 2, y1 + 2), lab, fill=col, font=f)
        im.save(os.path.join(HERE, '..', 'img', 'annotated.png'))
