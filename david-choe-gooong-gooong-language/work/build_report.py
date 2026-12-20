#!/usr/bin/env python3
"""Build index.html for the r/codes 123x98l "Art Community Cipher posing as a fake language" report.

Run from anywhere:  python3 work/build_report.py
Glyph boxes are in ORIGINAL photo pixels (src/originals/*), readings are hand transcriptions.
"""
import json, os, html

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---------------------------------------------------------------- glyph data
# src: "choe" = David Choe's own label on the page, "key" = read with the page-2 key,
#      "inferred" = composed from key parts but not labelled, "unkeyed" = contains a part the key does not define.
PAGES = [
 {"n": 1, "img": "img/page1.jpg", "W": 3024, "H": 4032,
  "title": "Page 1: a sentence, labelled by the artist",
  "glyphs": [
   ("GO!", [495, 330, 270, 170], "choe", "circle (G) held up by a bar (O). Choe: “the line holds it in and then there’s nothing to root it down, so he’s jumping”"),
   ("G", [725, 352, 108, 96], "choe", "free circle = G (Choe writes G with a bar over it)"),
   ("G", [858, 356, 104, 94], "choe", "free circle = G"),
   ("GUUUH", [1052, 278, 125, 337], "choe", "circle at the bottom of a trunk (the key spells it GUUUUH)"),
   ("GJEUUNG", [1240, 255, 190, 385], "choe", "GJE cup on top, circle half-way down the trunk, slanted foot"),
   ("GGJENG", [1460, 300, 190, 320], "choe", "head G + GJE arms + NG legs"),
   ("GJENG", [1686, 308, 194, 335], "choe", "GJE cup + NG legs"),
   ("GJENG", [1903, 303, 210, 330], "choe", "GJE cup + NG legs"),
   ("… (silent)", [2245, 200, 64, 410], "choe", "silent tree trunk with a dot. Choe: “silent silent silent silent, like dot dot dot while you’re texting, thinking about what you’re gonna write”"),
   ("… (silent)", [2349, 200, 63, 412], "choe", "silent trunk"),
   ("… (silent)", [2469, 200, 54, 382], "choe", "silent trunk"),
   ("… (silent)", [2583, 200, 52, 392], "choe", "silent trunk"),
   ("NGU·G·NGA", [1173, 707, 402, 231], "inferred", "NGU bracket ] + circle G + NGA bracket [ (unlabelled)"),
   ("G·OOOOOOOOO·…·UNG", [1596, 655, 244, 1416], "inferred", "head G, nine O bars, a very long silent trunk, a bent UNG foot: a drawn-out “Goooooooooo…ung”"),
   ("GGHEEEH", [1894, 662, 121, 311], "inferred", "trunk with three stacked circles, as in the key"),
   ("GGHEEEH", [2014, 661, 127, 304], "inferred", "trunk with three stacked circles"),
   ("[Y]", [2291, 661, 144, 274], "unkeyed", "trunk with a V on top: not in the key (perhaps OOEE+OOAH, or NG upside down)"),
   ("NG", [2440, 700, 125, 270], "inferred", "trunk + three-pronged roots (the key’s GNG has the same roots)"),
   ("NG", [2570, 700, 120, 270], "inferred", "trunk + two legs = NG"),
   ("GJENG", [405, 2181, 270, 357], "choe", "“Gjeng”"),
   ("GJENG", [680, 2148, 218, 375], "choe", "“gjeng”"),
   ("GJENG", [893, 2132, 211, 369], "choe", "“gjeng” (cup drawn tilted)"),
   ("GOONG", [1158, 2105, 225, 399], "choe", "head G + 2 bars OO + legs NG"),
   ("GOONG", [1455, 2180, 196, 410], "choe", "flat ‘hat’ head + 2 bars + legs"),
   ("GOONG", [1665, 2188, 253, 391], "choe", "head + 2 slanted bars + legs"),
   ("GOONG", [2066, 2224, 232, 382], "choe", "labelled GOONG; drawn with three bars (= GOOONG by the key)"),
   ("G", [1663, 2908, 161, 164], "choe", "circle"),
   ("G", [1834, 2900, 177, 174], "choe", "circle"),
   ("CLICK", [1565, 3198, 135, 340], "choe", "labelled CLICK, drawn as an open spiral (the key’s open spiral is ‘clearing throat’)"),
   ("CLICK", [1700, 3198, 112, 340], "choe", "spiral"),
   ("CLICK", [1812, 3198, 163, 340], "choe", "spiral"),
   ("CLICK", [1975, 3198, 228, 340], "choe", "spiral"),
   ("GONG", [2229, 3174, 355, 574], "choe", "big head G + one bar O + legs NG"),
  ]},
 {"n": 2, "img": "img/page2.jpg", "W": 2940, "H": 3614,
  "title": "Page 2: the key and sample words",
  "glyphs": [
   ("GJE", [263, 33, 225, 134], "choe", "cup open upwards ⊔"),
   ("GJA", [240, 190, 275, 127], "choe", "cup open downwards ⊓"),
   ("GWE", [546, 110, 366, 206], "choe", "bar, left end down, right end up (label GWA overwritten to GWE)"),
   ("GWA", [542, 362, 367, 229], "choe", "bar, left end up, right end down"),
   ("NGU", [249, 514, 148, 231], "choe", "bracket ] (a crossed-out ‘GUE’ under it)"),
   ("NGA", [468, 459, 119, 229], "choe", "bracket ["),
   ("EENG", [1036, 138, 266, 195], "choe", "triangle with a gap in its base"),
   ("EEE", [1277, 51, 215, 210], "choe", "closed triangle (the first E is written over another letter)"),
   ("[▽]", [1572, 63, 216, 132], "unkeyed", "downward triangle, drawn without a label (AAA by analogy? u/0x101A1A0C’s guess)"),
   ("ENG", [1529, 246, 226, 135], "choe", "triangle with only the left half of its base"),
   ("NG", [1040, 471, 245, 164], "choe", "caret ∧"),
   ("UNG", [1390, 455, 115, 125], "choe", "short falling stroke: “almost silent, under breath, like grunting”"),
   ("[∧]", [1733, 422, 195, 152], "unkeyed", "a second caret, unlabelled (another NG?)"),
   ("OOAH", [2056, 89, 213, 159], "choe", "rising stroke /"),
   ("O", [2035, 285, 240, 50], "choe", "level stroke —"),
   ("OOEE", [1939, 346, 371, 195], "choe", "falling stroke \\"),
   ("G", [2335, 95, 121, 201], "choe", "circle"),
   ("(silent)", [2640, 150, 60, 350], "choe", "“SILENT TREE TRUNK TO HANG ALL FRUIT”"),
   ("(clearing throat)", [2015, 612, 154, 178], "choe", "open spiral"),
   ("(click under tongue)", [2228, 639, 216, 165], "choe", "spiral inside a circle"),
   ("NGA·G·NGU ×2", [213, 983, 165, 285], "inferred", "two bracketed circles, one above the other"),
   ("GUH·GUUH·GUUUUH", [459, 940, 199, 671], "inferred", "circles at the top, middle and bottom of one trunk"),
   ("GUH·GUUUUH", [921, 918, 188, 681], "inferred", "circles at the top and bottom of one trunk"),
   ("GGHEEEH", [1290, 928, 239, 703], "choe", "three stacked circles"),
   ("GGHEH", [1581, 923, 178, 668], "choe", "two stacked circles"),
   ("GUUUUH", [1931, 940, 155, 562], "choe", "circle at the bottom of the trunk"),
   ("GUUH", [2171, 942, 128, 566], "choe", "circle half-way down"),
   ("GUH", [2495, 926, 145, 654], "choe", "circle at the top"),
   ("G·GJE·GJA", [331, 1699, 377, 583], "inferred", "head, GJE arms, GJA feet"),
   ("GO", [895, 1678, 369, 513], "inferred", "head + one level bar"),
   ("G·OOAH·UNG", [1338, 1675, 174, 445], "inferred", "head, one rising stroke, bent foot"),
   ("G·OOEE·OOEE·OOEE·NG", [1586, 1668, 258, 557], "inferred", "head, three falling strokes, legs"),
   ("G·OOO·UNG", [1973, 1682, 269, 564], "inferred", "head, three bars, one foot"),
   ("GUH·GGHEH", [2479, 1701, 151, 553], "inferred", "circle on top, two stacked circles at the bottom"),
   ("G·GWE·GWE", [369, 2372, 390, 471], "inferred", "head; two bars each with the left end down and the right end up"),
   ("GJE·G·GJA", [956, 2321, 275, 287], "inferred", "cup up, circle, cup down"),
   ("GOOONG", [1589, 2327, 298, 507], "choe", "Choe writes the parts beside it: G / O O O / NG"),
   ("GOONG", [1922, 2329, 278, 538], "choe", "head + 2 bars + legs"),
   ("GONG", [2236, 2327, 246, 476], "choe", "head + 1 bar + legs"),
   ("GJA·G·G·NG", [2635, 2308, 304, 422], "inferred", "a down-cup on the trunk with a circle hanging from each end, three-pronged roots"),
   ("G·GJA·GJE·G", [990, 2661, 299, 447], "inferred", "head, down-cup, up-cup, circle"),
   ("G·GWA·GJA", [380, 2858, 351, 415], "inferred", "head, bar (left end up, right end down), down-cup"),
   ("GWA·G", [934, 3065, 351, 400], "inferred", "bar with left end up and a circle hanging from the right end"),
   ("GJA", [433, 3276, 216, 315], "inferred", "down-cup on a trunk"),
   ("GGJEOGJA", [1462, 2936, 325, 543], "choe", "head, GJE arms, an S-shaped stroke, GJA feet"),
   ("NG", [1954, 2954, 188, 397], "choe", "trunk + two legs"),
   ("UNG", [2194, 2932, 151, 371], "choe", "trunk + one bent foot"),
   ("OOAAEE", [2393, 2885, 245, 412], "choe", "OOAH, O and OOEE strokes fanning from one point"),
   ("GNG", [2708, 2765, 218, 534], "choe", "head + trunk + three-pronged roots"),
  ]},
 {"n": 3, "img": "img/page3.jpg", "W": 3024, "H": 4032,
  "title": "Page 3: the unlabelled page",
  "glyphs": [
   ("G·O·EENG", [671, 169, 411, 383], "key", "head, one bar, legs with a gap between the feet (EENG). u/0x101A1A0C: “sounds like going”"),
   ("OOEE·O·OOAH·NG", [1254, 148, 242, 459], "key", "falling, level and rising strokes meeting at a point right of the trunk; three-pronged roots"),
   ("OOEE·O·OOEE", [1570, 187, 236, 392], "key", "falling stroke, level stroke, falling stroke (a mirrored Z)"),
   ("OOEE·O·OOEE", [1894, 210, 251, 392], "key", "the same glyph again"),
   ("OOEE·OOAH·O·OOAH·OOEE", [2292, 243, 220, 324], "key", "two crossing pairs of strokes with a level bar between (a bow-tie)"),
   ("GUUUUH·UNG", [251, 745, 135, 290], "key", "circle at the bottom of the trunk, then a little foot"),
   ("GUUH·UNG", [326, 745, 150, 290], "key", "circle half-way down, foot"),
   ("GUH·UNG", [396, 745, 140, 290], "key", "circle on top, foot (or G·UNG)"),
   ("UNG", [531, 760, 70, 270], "key", "trunk + bent foot"),
   ("UNG", [601, 760, 80, 270], "key", "trunk + bent foot"),
   ("UNG (mirrored)", [696, 760, 100, 270], "unkeyed", "foot bends to the LEFT; the key only shows the right-hand form"),
   ("UNG", [811, 760, 120, 270], "key", "trunk + bent foot"),
   ("UNG", [896, 770, 105, 260], "key", "trunk + bent foot"),
   ("UNG", [986, 780, 110, 250], "key", "trunk + bent foot"),
   ("O·(click)·O·UNG", [1323, 785, 236, 310], "key", "a click-spiral circle on a cross, arms O and O, bent foot"),
   ("O·GUUH·O", [1590, 797, 268, 345], "key", "circle half-way down a trunk, with a level arm on each side"),
   ("O·GUUH·O·EEE", [2037, 857, 225, 331], "key", "the same, standing on a closed triangle"),
   ("(clearing throat)", [2303, 958, 136, 158], "key", "open spiral"),
   ("(clearing throat)", [2439, 958, 136, 158], "key", "open spiral"),
   ("[▽]·EEE", [340, 1181, 237, 415], "unkeyed", "downward triangle on top (unlabelled in the key), closed triangle below"),
   ("G·EEE", [714, 1222, 210, 347], "key", "head, trunk, closed triangle"),
   ("G·ENG", [1026, 1236, 238, 329], "key", "triangle with only the left half of its base"),
   ("G·ENG (mirrored)", [1281, 1238, 229, 320], "unkeyed", "triangle with only the RIGHT half of its base"),
   ("G·[_|]·ENG (mirrored)", [1641, 1244, 259, 315], "unkeyed", "head; a bar whose right end turns up (half of a GJE cup); right-half triangle. u/0x101A1A0C read it G O missing_4 missing_3"),
   ("GJE·G", [2084, 1259, 196, 234], "key", "up-cup on top, circle at the bottom of a short trunk"),
   ("GJE·G·GJA", [2372, 1240, 173, 354], "key", "up-cup, circle, down-cup"),
   ("NGU·(click)·NGA", [2558, 1343, 333, 135], "key", "] bracket, click-spiral circle, [ bracket"),
   ("GJA·G·GJE", [390, 1716, 208, 292], "key", "down-cup, circle, up-cup"),
   ("G·[|_]·[|‾]", [756, 1666, 246, 297], "unkeyed", "head; upper bar with its LEFT end up; lower bar with its LEFT end down (half-cups)"),
   ("[|_]·[|‾]", [1158, 1676, 222, 247], "unkeyed", "the same two half-cups without a head"),
   ("G·[_|]·EEE", [1491, 1669, 235, 263], "unkeyed", "head; bar with its RIGHT end up; closed triangle"),
   ("G·[|_]·NG", [1774, 1639, 225, 281], "unkeyed", "head; bar with its LEFT end up; legs"),
   ("O·O·O", [2132, 1649, 185, 345], "key", "three bars on a headless trunk"),
   ("O·O·O·O·O·O·O", [2405, 1709, 232, 581], "key", "seven bars"),
   ("NGA·G·NGU", [2586, 1591, 291, 167], "key", "[ bracket, circle, ] bracket"),
   ("OOEE·OOAH·OOAH·OOEE·NG", [479, 2280, 315, 663], "key", "an X over a diamond on a tall trunk, three-pronged roots"),
   ("[|_]·[_|]", [447, 3138, 261, 423], "unkeyed", "upper bar with its left end up, lower bar with its right end up"),
   ("(clearing throat)·GJA·GJA", [783, 3142, 229, 367], "key", "spiral head over two down-cups"),
   ("the fruit tree", [1031, 2083, 973, 1371], "key",
    "A compound ‘tree’: open spiral (clearing throat) on top of the main trunk; LEFT branch = a big circle with a small circle above it and to its right, and a little figure G·UUH·NG hanging off its left arm; RIGHT branch = a big circle with small circles left and below, and a GGHEEEH trunk on its right arm; lower trunk = the bow-tie OOEE OOAH O OOAH OOEE; roots = two levels of NG with root-hairs. The order to read the branches is not given anywhere. u/0x101A1A0C read it as: (clearing throat) G GUUH NG O G O G O GUH O GGHEEEH OOEE OOAH G OOAH OOEE OOAH OOEE NG NG OOAH OOEE … NG NG"),
  ]},
]

# key table rows: (component id for the SVG renderer, sound, description, source)
KEY = [
 ("trunk", "(silent)", "vertical line: “SILENT TREE TRUNK TO HANG ALL FRUIT”", "page 2, labelled"),
 ("G", "G", "free circle; as a head on a figure it is the G that starts the word", "page 2, labelled"),
 ("GUH", "GUH", "circle on top of a bare trunk", "page 2, labelled"),
 ("GUUH", "GUUH", "circle half-way down", "page 2, labelled"),
 ("GUUUUH", "GUUUUH", "circle at the bottom (page 1 spells it GUUUH)", "page 2, labelled"),
 ("GGHEH", "GGHEH", "two stacked circles", "page 2, labelled"),
 ("GGHEEEH", "GGHEEEH", "three stacked circles", "page 2, labelled"),
 ("O", "O", "level stroke — (each bar on a figure adds one O: GONG, GOONG, GOOONG)", "page 2, labelled + video"),
 ("OOAH", "OOAH", "rising stroke /", "page 2, labelled"),
 ("OOEE", "OOEE", "falling stroke \\", "page 2, labelled"),
 ("OOAAEE", "OOAAEE", "rising, level and falling strokes from one point", "page 2, labelled"),
 ("GJE", "GJE", "cup open upwards ⊔", "page 2, labelled"),
 ("GJA", "GJA", "cup open downwards ⊓", "page 2, labelled"),
 ("GWE", "GWE", "bar, left end down, right end up", "page 2, labelled"),
 ("GWA", "GWA", "bar, left end up, right end down", "page 2, labelled"),
 ("NGU", "NGU", "bracket ]", "page 2, labelled"),
 ("NGA", "NGA", "bracket [", "page 2, labelled"),
 ("NG", "NG", "two legs / caret ∧ (a three-pronged root is also used)", "page 2, labelled"),
 ("UNG", "UNG", "one bent foot; “almost silent, under breath, like grunting”", "page 2, labelled"),
 ("EEE", "EEE", "closed triangle", "page 2, labelled"),
 ("EENG", "EENG", "triangle with a gap in the middle of its base", "page 2, labelled"),
 ("ENG", "ENG", "triangle with only the left half of its base", "page 2, labelled"),
 ("THROAT", "(clearing throat)", "open spiral", "page 2, labelled"),
 ("CLICK", "(click under tongue)", "spiral inside a circle (page 1 also labels open spirals CLICK)", "page 2, labelled"),
 ("TRIDOWN", "? (AAA?)", "downward triangle, drawn in the key but never labelled", "page 2, unlabelled"),
 ("L_UP", "?", "half-cup: bar with only its LEFT end turned up |_", "page 3 only"),
 ("L_DN", "?", "half-cup: bar with only its LEFT end turned down |‾", "page 3 only"),
 ("R_UP", "? (GE?)", "half-cup: bar with only its RIGHT end turned up _|", "page 3 only; u/0x101A1A0C’s guess GE"),
]

SRC_LABEL = {"choe": "Choe’s label", "key": "read with the key", "inferred": "inferred from key parts", "unkeyed": "contains an unkeyed part"}


def esc(s):
    return html.escape(s, quote=True)


def overlay(page):
    W, H = page["W"], page["H"]
    out = [f'<div class="ov" id="ov{page["n"]}"><img src="{page["img"]}" alt="{esc(page["title"])}" loading="lazy">']
    for i, (read, (x, y, w, h), src, note) in enumerate(page["glyphs"]):
        gid = f'p{page["n"]}g{i+1}'
        out.append(f'<button class="box {src}" id="{gid}" style="left:{x/W*100:.2f}%;top:{y/H*100:.2f}%;width:{w/W*100:.2f}%;height:{h/H*100:.2f}%" '
                   f'data-read="{esc(read)}" data-src="{src}" data-note="{esc(note)}" data-n="{page["n"]}.{i+1}" title="{page["n"]}.{i+1}: {esc(read)}"></button>')
    out.append('</div>')
    out.append(f'<div class="info" id="info{page["n"]}">Click a box to read that glyph.</div>')
    return "\n".join(out)


def table(page):
    rows = []
    for i, (read, box, src, note) in enumerate(page["glyphs"]):
        gid = f'p{page["n"]}g{i+1}'
        rows.append(f'<tr data-target="{gid}"><td>{page["n"]}.{i+1}</td><td class="rd">{esc(read)}</td><td><span class="tag {src}">{SRC_LABEL[src]}</span></td><td>{esc(note)}</td></tr>')
    return ('<table class="tr"><thead><tr><th>#</th><th>Reading</th><th>Basis</th><th>What is drawn</th></tr></thead><tbody>'
            + "\n".join(rows) + '</tbody></table>')


def aloud(page):
    words = [g[0] for g in page["glyphs"]]
    return " · ".join(esc(w) for w in words)


def counts(page):
    c = {}
    for g in page["glyphs"]:
        c[g[2]] = c.get(g[2], 0) + 1
    return ", ".join(f'{v} {SRC_LABEL[k][0].lower()+SRC_LABEL[k][1:] if k!="choe" else SRC_LABEL[k]}' for k, v in sorted(c.items(), key=lambda kv: -kv[1]))


def key_table():
    rows = []
    for cid, sound, desc, src in KEY:
        rows.append(f'<tr><td class="ks"><span class="kg" data-comp="{cid}"></span></td><td class="rd">{esc(sound)}</td><td>{esc(desc)}</td><td>{esc(src)}</td></tr>')
    return ('<table class="kt"><thead><tr><th>Part</th><th>Sound</th><th>Shape</th><th>Where it is defined</th></tr></thead><tbody>'
            + "\n".join(rows) + '</tbody></table>')


def main():
    tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
    rep = {
        "{{KEYTABLE}}": key_table(),
        "{{OV1}}": overlay(PAGES[0]), "{{TB1}}": table(PAGES[0]), "{{AL1}}": aloud(PAGES[0]), "{{CN1}}": counts(PAGES[0]),
        "{{OV2}}": overlay(PAGES[1]), "{{TB2}}": table(PAGES[1]), "{{CN2}}": counts(PAGES[1]),
        "{{OV3}}": overlay(PAGES[2]), "{{TB3}}": table(PAGES[2]), "{{AL3}}": aloud(PAGES[2]), "{{CN3}}": counts(PAGES[2]),
        "{{N1}}": str(len(PAGES[0]["glyphs"])), "{{N2}}": str(len(PAGES[1]["glyphs"])), "{{N3}}": str(len(PAGES[2]["glyphs"])),
    }
    for k, v in rep.items():
        tpl = tpl.replace(k, v)
    assert "{{" not in tpl, [l for l in tpl.split("\n") if "{{" in l][:3]
    open(os.path.join(ROOT, "index.html"), "w", encoding="utf-8").write(tpl)
    json.dump({"pages": [{"n": p["n"], "img": p["img"], "W": p["W"], "H": p["H"], "title": p["title"],
                          "glyphs": [{"read": g[0], "box_xywh": g[1], "basis": g[2], "note": g[3]} for g in p["glyphs"]]} for p in PAGES],
               "key": [{"part": k[0], "sound": k[1], "shape": k[2], "source": k[3]} for k in KEY]},
              open(os.path.join(ROOT, "data", "transcription.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("wrote index.html and data/transcription.json;", sum(len(p["glyphs"]) for p in PAGES), "glyphs")


if __name__ == "__main__":
    main()
