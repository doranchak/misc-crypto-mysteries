#!/usr/bin/env python3
"""Transcription + structural analysis of the notebook glyph grids
(r/codes 1yxjdv7, "Found this in a note book? I cant figure it out").

Writes:
  ../transcription.json   every cell: block, row, column, glyphs as drawn,
                          normalised digits, bounding box in the post image
  ../transcription.txt    plain-text transcription
  ../results/analysis.txt the checks below and their outcome

Glyph key used in the "drawn" strings
  |   single stroke             L   stroke + foot (L)
  F   stroke + top & middle bar  E   stroke + middle & bottom bar (an E drawn
                                      without its top bar; once perhaps full)
  °   small raised circle
  O   large circle               o   small circle on the line
  •   filled dot                 ı̊   stroke with a circle on top ("lollipop")
  *   suffix: the cell is drawn in the "ringed" style of block 4
      (circles added at every stroke end)
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# ---------------------------------------------------------------- data
# (block, row, col, drawn, bbox in the 2340x1080 post image, note)
# Blocks are numbered top to bottom on the page; rows/cols from the top-left.
CELLS = [
    # Block 1: one row of four + the first column (the rest never written)
    (1, 1, 1, "|°", (1012, 64, 1038, 104), ""),
    (1, 1, 2, "|°", (1060, 64, 1092, 106), "a repeat of cell 1: the rotation BCDA needs a bare ° (C's top) here, so probably a slip; block 1 was abandoned after its first column"),
    (1, 1, 3, "E°", (1116, 76, 1148, 101), ""),
    (1, 1, 4, "L°", (1168, 82, 1208, 108), ""),
    (1, 2, 1, "LF", (1010, 116, 1050, 142), ""),
    (1, 3, 1, "LL", (1008, 146, 1052, 176), ""),
    (1, 4, 1, "o", (1010, 180, 1034, 200), ""),
    # Block 2 (four large circles "0000" stand in a column to its left)
    (2, 1, 1, "L°", (966, 264, 1012, 300), ""),
    (2, 1, 2, "ı̊o", (1024, 262, 1061, 292), "the lone stroke has a ring on top, as in the A4 cell"),
    (2, 1, 3, "o", (1076, 266, 1099, 287), ""),
    (2, 1, 4, "E°", (1116, 262, 1154, 291), "the raised circle is squashed to a tick"),
    (2, 2, 1, "O", (963, 299, 992, 333), "large circle"),
    (2, 2, 2, "LF", (1017, 306, 1052, 333), ""),
    (2, 2, 3, "|F", (1059, 304, 1097, 333), ""),
    (2, 2, 4, "F", (1116, 304, 1144, 333), ""),
    (2, 3, 1, "O", (963, 334, 992, 363), "large circle"),
    (2, 3, 2, "LL", (1012, 339, 1047, 361), ""),
    (2, 3, 3, "|L", (1059, 339, 1099, 363), ""),
    (2, 3, 4, "L", (1114, 342, 1139, 363), ""),
    (2, 4, 1, "ı̊", (968, 367, 989, 411), ""),
    (2, 4, 2, "•", (1012, 382, 1034, 403), "filled dot instead of a ring"),
    (2, 4, 3, "L|", (1054, 382, 1092, 408), ""),
    (2, 4, 4, "||", (1116, 384, 1144, 408), ""),
    # Block 3
    (3, 1, 1, "E°", (937, 464, 984, 508), ""),
    (3, 1, 2, "L°", (992, 459, 1034, 493), ""),
    (3, 1, 3, "|°", (1049, 452, 1082, 486), ""),
    (3, 1, 4, "o", (1097, 447, 1122, 466), ""),
    (3, 2, 1, "E", (939, 524, 974, 553), ""),
    (3, 2, 2, "o", (994, 512, 1017, 531), ""),
    (3, 2, 3, "LE", (1037, 502, 1094, 531), ""),
    (3, 2, 4, "|E", (1102, 507, 1144, 531), ""),
    (3, 3, 1, "L", (942, 557, 977, 588), ""),
    (3, 3, 2, "o", (989, 554, 1017, 576), ""),
    (3, 3, 3, "LL", (1034, 547, 1079, 573), ""),
    (3, 3, 4, "|L", (1099, 549, 1129, 573), ""),
    (3, 4, 1, "||", (947, 597, 977, 628), ""),
    (3, 4, 2, "ı̊", (1002, 589, 1022, 628), "ring filled in"),
    (3, 4, 3, "o", (1042, 594, 1064, 613), ""),
    (3, 4, 4, "L|", (1089, 589, 1129, 618), ""),
    # Block 4 (partly redrawn in the ringed style)
    (4, 1, 1, "o", (907, 740, 932, 776), ""),
    (4, 1, 2, "E°", (959, 724, 1009, 760), ""),
    (4, 1, 3, "L°", (1035, 710, 1079, 750), ""),
    (4, 1, 4, "|°", (1102, 700, 1139, 746), ""),
    (4, 2, 1, "ı̊ı̊3*", (905, 784, 999, 850), "ringed |E: both strokes get a ring on top, the bars end in curls"),
    (4, 2, 2, "E", (1009, 784, 1049, 816), ""),
    (4, 2, 3, "o", (1059, 780, 1089, 810), ""),
    (4, 2, 4, "LE", (1105, 767, 1159, 793), ""),
    (4, 3, 1, "ı̊ı̊o*", (912, 860, 999, 916), "ringed |L"),
    (4, 3, 2, "ı̊o*", (999, 850, 1049, 890), "ringed L"),
    (4, 3, 3, "o", (1062, 830, 1089, 856), ""),
    (4, 3, 4, "ı̊oı̊o*", (1102, 797, 1176, 846), "ringed LL"),
    (4, 4, 1, "ı̊oı̊*", (915, 920, 992, 980), "ringed L|"),
    (4, 4, 2, "ı̊ı̊*", (999, 910, 1049, 970), "ringed ||"),
    (4, 4, 3, "ı̊", (1065, 897, 1092, 946), ""),
    (4, 4, 4, "o", (1105, 900, 1132, 933), ""),
]
ZEROS_BOX = (887, 345, 921, 453)   # the "0000" column beside block 2

# Ringed glyphs, written out as the plain glyphs they decorate.
RINGED = {"ı̊ı̊3*": "|E", "ı̊ı̊o*": "|L", "ı̊o*": "L", "ı̊oı̊o*": "LL", "ı̊oı̊*": "L|", "ı̊ı̊*": "||"}

GLYPH_DIGIT = {"|": 1, "\u0131": 1, "L": 2, "F": 3, "E": 3}
RING = "\u030a"   # combining ring above: \u0131 + RING = stroke with a ring on top
CIRCLES = set("°oO•")


def digits(drawn):
    """Drawn glyph string -> list of base-4 digits (circles = 0)."""
    s = RINGED.get(drawn, drawn)
    if s == "ı̊o":          # B1 of block 2: ringed lone stroke + circle = |°
        s = "|°"
    out = []
    for ch in s:
        if ch == RING:
            continue
        if ch in CIRCLES:
            out.append(0)
        elif ch in GLYPH_DIGIT:
            out.append(GLYPH_DIGIT[ch])
        else:
            raise ValueError(f"unknown glyph {ch!r} in {drawn!r}")
    return out


def value(ds):
    v = 0
    for d in ds:
        v = v * 4 + d
    return v


def main():
    rows = []
    for b, r, c, drawn, box, note in CELLS:
        ds = digits(drawn)
        lone_circle = RINGED.get(drawn, drawn) in ("o", "O", "•")
        rows.append({
            "block": b, "row": r, "col": c, "drawn": drawn,
            "plain": RINGED.get(drawn, drawn).replace("ı̊o", "|°") if drawn == "ı̊o" else RINGED.get(drawn, drawn),
            "ringed": drawn.endswith("*"),
            "digits": "".join(map(str, ds)),
            "value": value(ds),
            "lone_circle": lone_circle,
            "bbox": list(box), "note": note,
        })

    # ---- column identities: blocks 2-4 are full 4x4 grids
    grid = {}
    for x in rows:
        grid[(x["block"], x["row"], x["col"])] = x

    def col(b, c):
        return tuple(grid[(b, r, c)]["digits"] if not grid[(b, r, c)]["lone_circle"] else "o" for r in range(1, 5))

    lines = []
    P = lines.append
    P("Structural analysis of r/codes 1yxjdv7 notebook grids")
    P("=" * 60)
    P("")
    P("1. Glyphs -> digits (stroke count): circle/dot = 0, | = 1, L = 2, F/E = 3.")
    P("   A lone | is drawn with a ring on top (ı̊) so it cannot be taken for a column rule.")
    P("")
    P("2. Columns of each full block, top to bottom (lone circle shown as o):")
    names = {}
    for b in (2, 3, 4):
        for c in range(1, 5):
            if col(b, c) not in names:
                names[col(b, c)] = "ABCD"[len(names)]
    for b in (2, 3, 4):
        order = "".join(names[col(b, c)] for c in range(1, 5))
        P(f"   block {b}: " + "  ".join("[" + ",".join(col(b, c)) + "]" for c in range(1, 5)) + f"   = {order}")
    inv = {v: k for k, v in names.items()}
    P("   column names: " + "; ".join(f"{k}=[{','.join(inv[k])}]" for k in "ABCD"))
    b1col = tuple(grid[(1, r, 1)]["digits"] if not grid[(1, r, 1)]["lone_circle"] else "o" for r in range(1, 5))
    b1top = [grid[(1, 1, c)]["digits"] for c in range(1, 5)]
    tops = [inv[k][0] for k in "BCDA"]
    P(f"   block 1 first column [{','.join(b1col)}] = {names.get(b1col, '?')}; top row {b1top}"
      f" vs tops of B C D A {tops}: 3 of 4 agree (cell 2 repeats cell 1, a slip)"
      f" -> block 1 is rotation BCDA, abandoned after one column")
    orders = ["".join(names[col(b, c)] for c in range(1, 5)) for b in (2, 3, 4)]
    rot = lambda s: s[-1] + s[:-1]
    ok = rot("BCDA") == orders[0] and rot(orders[0]) == orders[1] and rot(orders[1]) == orders[2]
    P(f"   page order BCDA -> {orders[0]} -> {orders[1]} -> {orders[2]}: each block = previous rotated one column right: {ok}")
    P("")

    # ---- the value table
    P("3. Each cell read as a base-4 numeral (tens digit first, leading 0 dropped):")
    for b in (2, 3, 4):
        P(f"   block {b}:")
        for r in range(1, 5):
            vals = []
            for c in range(1, 5):
                x = grid[(b, r, c)]
                vals.append(" o" if x["lone_circle"] and not (r == 1) else f"{x['value']:2d}")
            P("     " + "  ".join(vals))
    P("")
    # check the arithmetic rule on block 2 (A B C D order)
    expected = {}
    for k, colname in enumerate("ABCD"):
        t = 3 - k                       # A=3 ... D=0 (fours digit)
        for r, (dt, u) in enumerate([(-1, 0), (0, 3), (0, 2), (1, 1)], start=1):
            expected[(colname, r)] = ((t + dt) % 4) * 4 + u
    hits = miss = blank = 0
    blanks = []
    for b in (2, 3, 4):
        for c in range(1, 5):
            cn = names[col(b, c)]
            for r in range(1, 5):
                x = grid[(b, r, c)]
                e = expected[(cn, r)]
                if x["lone_circle"] and r != 1:
                    blank += 1
                    blanks.append(e)
                elif x["value"] == e:
                    hits += 1
                else:
                    miss += 1
                    P(f"   MISMATCH block {b} r{r}c{c}: {x['drawn']} = {x['value']} expected {e}")
    P("4. Rule: column with fours-digit t holds, top to bottom,")
    P("   (t-1)*4+0, t*4+3, t*4+2, (t+1)*4+1  (mod 16), with A,B,C,D = t 3,2,1,0.")
    P(f"   blocks 2-4: {hits} cells match, {miss} mismatch, {blank} hold a plain circle")
    P(f"   the plain-circle cells are always where {sorted(set(blanks))} would go")
    present = sorted({grid[(2, r, c)]["value"] for r in range(1, 5) for c in range(1, 5)
                      if not (grid[(2, r, c)]["lone_circle"] and r != 1)})
    P(f"   values written in block 2: {present}  (= 0..12, each once)")
    P("")
    P("5. Block 4 'ringed' style: circles added to every stroke end of | L E;")
    P("   a ringed | is exactly the ı̊ already used for the lone 1 in blocks 2-3.")
    P("")

    # ---- no text hidden in reading orders
    P("6. Do the values spell anything? (A=0 and A=1, rows/columns, both directions)")
    words_found = []
    for b in (2, 3, 4):
        M = [[grid[(b, r, c)] for c in range(1, 5)] for r in range(1, 5)]
        seqs = {
            "rows LR": [M[r][c] for r in range(4) for c in range(4)],
            "rows RL": [M[r][c] for r in range(4) for c in range(3, -1, -1)],
            "cols TB": [M[r][c] for c in range(4) for r in range(4)],
            "cols BT": [M[r][c] for c in range(4) for r in range(3, -1, -1)],
        }
        for nm, seq in seqs.items():
            for a in (0, 1):
                s = "".join(("." if (x["lone_circle"] and x["row"] != 1) else chr(65 + x["value"] - a) if 0 <= x["value"] - a < 26 else "?") for x in seq)
                words_found.append(f"   block {b} {nm} A={a}: {s}")
    lines.extend(words_found[:6])
    wl = os.path.expanduser("~/projects/github/kryptos/ciphers/cipher-generator/english_words__practicalcryptography_percentile_99.txt")
    hits = []
    if os.path.exists(wl):
        words = {w.strip().upper() for w in open(wl, encoding="utf-8", errors="ignore") if len(w.strip()) >= 4}
        for line in words_found:
            s = line.split(": ", 1)[1]
            for i in range(len(s)):
                for j in range(i + 4, len(s) + 1):
                    if s[i:j] in words:
                        hits.append((line.split(":")[0].strip(), s[i:j]))
        P(f"   ... {len(words_found)} strings checked against {len(words)} dictionary words of 4+ letters:"
          f" {len(hits)} hit(s) {hits if hits else ''}")
    else:
        P(f"   ... {len(words_found)} strings (word list not found; checked by eye only)")
    P("")
    out = "\n".join(lines) + "\n"
    with open(os.path.join(ROOT, "results", "analysis.txt"), "w", encoding="utf-8") as f:
        f.write(out)
    print(out)

    with open(os.path.join(ROOT, "transcription.json"), "w", encoding="utf-8") as f:
        json.dump({
            "source": "https://www.reddit.com/r/codes/comments/1yxjdv7/found_this_in_a_note_book_i_cant_figure_it_out/",
            "source_note": "r/codes copy since removed; the same photo was cross-posted the same day",
            "cross_posts": [
                "https://www.reddit.com/r/Decoders/comments/1yxj3vg/secret_code/",
                "https://www.reddit.com/r/whatdoesthismean/comments/1yxj4gk/secret_code/",
                "https://www.reddit.com/r/ciphers/comments/1yxj8kq/secret_code/",
                "https://www.reddit.com/r/gamecheats/comments/1yxja7d/secret_code_gaming/",
                "https://www.reddit.com/r/puzzle/comments/1yxje0o/found_this_in_a_note_book_i_cant_figure_it_out/",
            ],
            "op_context": "I found this in my boyfriends note book and google has not helped me. Can anyone tell me what this is or says ??",
            "image": "images/original-post-image.jpg",
            "image_size": [2340, 1080],
            "zeros_column_bbox": list(ZEROS_BOX),
            "glyph_key": {"|": "stroke (1)", "L": "stroke+foot (2)", "F": "stroke+2 bars, top (3)",
                          "E": "stroke+2 bars at middle and bottom, i.e. E without its top bar (3)",
                          "°": "raised small circle (0)", "o": "small circle (0)", "O": "large circle (0)",
                          "•": "dot (0)", "ı̊": "stroke with ring on top (1)", "*": "ringed style"},
            "column_names": {k: list(inv[k]) for k in "ABCD"},
            "block_orders": {"1": "BCDA (partial)", "2": orders[0], "3": orders[1], "4": orders[2]},
            "cells": rows,
        }, f, ensure_ascii=False, indent=1)

    # plain text transcription
    T = []
    T.append("r/codes 1yxjdv7 - notebook glyph grids - transcription")
    T.append("Glyphs: | stroke, L, F, E (E without top), E, ° raised circle, o/O circle, • dot, ı̊ ringed stroke, * = ringed style")
    T.append("Columns separated by ' / '. Digits in brackets: circle 0, | 1, L 2, F/E/E 3.")
    T.append("")
    T.append("Block 1 (top row + first column only)")
    T.append("  " + " / ".join(grid[(1, 1, c)]["drawn"] for c in range(1, 5)))
    for r in (2, 3, 4):
        T.append("  " + grid[(1, r, 1)]["drawn"])
    T.append("")
    T.append("(column of four large circles 'O O O O' to the left of block 2)")
    for b in (2, 3, 4):
        T.append("")
        T.append(f"Block {b}  (column order {orders[b - 2]})")
        for r in range(1, 5):
            cells = [grid[(b, r, c)] for c in range(1, 5)]
            pad = lambda t, n=6: t + " " * max(0, n - len(t.replace(RING, "")))
            T.append("  " + " / ".join(pad(x['drawn']) for x in cells) + "    [" + " ".join(f"{x['digits']:>2}" for x in cells) + "]")
    with open(os.path.join(ROOT, "transcription.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(T) + "\n")


if __name__ == "__main__":
    main()
