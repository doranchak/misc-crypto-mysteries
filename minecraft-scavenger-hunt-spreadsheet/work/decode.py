#!/usr/bin/env python3
"""Transcribe and decode u/Fit_Primary2712's scavenger-hunt spreadsheet.

Reads source/sheet.xlsx (the Google Sheets xlsx export), turns every cell
into a colour from its fill, and writes:

  transcription.json   the grid (rows 1-107) + the hidden-row text
  transcription.txt    the same grid as ASCII art
  results/decode.txt   the ten X Y Z triples, the reading check, and the
                       hidden-row Vigenere decryption

Standard library only.  Run from the report folder:
    python3 work/decode.py
"""
import json
import os
import re
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
COLS = "ABCDEFGHIJ"
# Fill ids in the xlsx: 2 = solid black, 3 = grey D9D9D9, 4 = white, 0 = none
FILL_CHAR = {0: ".", 2: "#", 3: "-", 4: "o"}
# Key: column -> digit, keyboard number row "1 2 3 4 5 6 7 8 9 0"
NUMBER_ROW = dict(zip(COLS, "1234567890"))
ZERO_FIRST = dict(zip(COLS, "0123456789"))   # the rejected alternative


def load_sheet(path):
    z = zipfile.ZipFile(path)
    sheet = z.read("xl/worksheets/sheet1.xml").decode()
    styles = z.read("xl/styles.xml").decode()
    shared = z.read("xl/sharedStrings.xml").decode()
    xfs = re.findall(r"<xf [^>]*?(?:/>|>.*?</xf>)",
                     styles.split("<cellXfs")[1].split("</cellXfs>")[0])
    fill_of_style = [int(re.search(r'fillId="(\d+)"', x).group(1)) for x in xfs]
    strings = [re.sub(r"<[^>]+>", "", si) for si in re.findall(r"<si>(.*?)</si>", shared, re.S)]
    merged = {}
    for c1, r1, c2, r2 in re.findall(r'<mergeCell ref="([A-Z]+)(\d+):([A-Z]+)(\d+)"/>', sheet):
        for r in range(int(r1), int(r2) + 1):
            merged[r] = (c1 + r1, c2 + r2)
    rows = {}
    for m in re.finditer(r'<row r="(\d+)"([^>]*?)(?:/>|>(.*?)</row>)', sheet):
        r = int(m.group(1))
        cells = {}
        for c in re.finditer(r'<c r="([A-Z]+)\d+" s="(\d+)"(?: t="(\w+)")?(?:/>|>(.*?)</c>)', m.group(3) or ""):
            col, style, typ, body = c.group(1), int(c.group(2)), c.group(3), c.group(4)
            value = None
            if typ == "s" and body:
                value = strings[int(re.search(r"<v>(\d+)</v>", body).group(1))]
            cells[col] = {"fill": FILL_CHAR[fill_of_style[style]], "value": value}
        rows[r] = {"hidden": 'hidden="1"' in m.group(2), "cells": cells}
    return rows, merged


def ascii_row(row, merged_here):
    """One 10-character line: '#' black, '-' grey, 'o' white, ' ' no style."""
    if merged_here:   # a merged bar: its colour is the colour of its A cell
        a = row["cells"].get("A", {"fill": " "})["fill"] if row else " "
        return a * 10 if a in "#o" else " " * 10
    return "".join(row["cells"].get(c, {"fill": " "})["fill"] if row else " " for c in COLS)


def split_blocks(lines):
    """Group rows into blocks: bar, digit rows, bar, digit rows, bar, digit rows."""
    blocks, cur = [], None
    for r, line in lines:
        if line.strip() in ("", "." * 10) or set(line) == {"."}:
            if cur:
                blocks.append(cur)
                cur = None
            continue
        if set(line) <= {"#", "o"} and len(set(line)) == 1:       # a bar
            if cur is None or len(cur["groups"]) == 3:
                if cur:
                    blocks.append(cur)
                cur = {"first_row": r, "groups": []}
            cur["groups"].append({"bar_row": r, "bar": line[0], "rows": []})
        else:                                                      # a digit row
            blacks = [i for i, ch in enumerate(line) if ch == "#"]
            assert len(blacks) == 1, (r, line)
            cur["groups"][-1]["rows"].append({"row": r, "col": COLS[blacks[0]]})
    if cur:
        blocks.append(cur)
    return blocks


def number(group, key):
    digits = "".join(key[d["col"]] for d in group["rows"])
    sign = "-" if group["bar"] == "#" else ""
    return sign + digits, int(sign + digits)


def vigenere_decrypt(text, key):
    out, j = [], 0
    for ch in text:
        if ch.isalpha():
            base = 65 if ch.isupper() else 97
            out.append(chr((ord(ch) - base - (ord(key[j % len(key)]) - 65)) % 26 + base))
            j += 1
        else:
            out.append(ch)
    return "".join(out)


def main():
    rows, merged = load_sheet(os.path.join(ROOT, "source", "sheet.xlsx"))
    last_visible = max(r for r, v in rows.items() if not v["hidden"])
    lines = []
    for r in range(1, last_visible + 1):
        lines.append((r, ascii_row(rows.get(r), r in merged)))
    blocks = split_blocks(lines)
    assert len(blocks) == 10 and all(len(b["groups"]) == 3 for b in blocks)

    hidden_text = next(c["value"] for r, v in rows.items() if v["hidden"]
                       for c in v["cells"].values() if c["value"])

    out = []
    out.append("Ten blocks, each = three numbers (X, Y, Z).")
    out.append("Bar above a number: black = minus, white = plus.")
    out.append("Each grey row = one digit; the black cell's column is a key on the")
    out.append("keyboard number row: A B C D E F G H I J = 1 2 3 4 5 6 7 8 9 0.\n")
    out.append(f"{'#':>2}  {'rows':>7}  {'X':>5} {'Y':>4} {'Z':>5}   columns read")
    coords = []
    for i, b in enumerate(blocks, 1):
        xyz = [number(g, NUMBER_ROW) for g in b["groups"]]
        cols = " | ".join(g["bar"] + ":" + "".join(d["col"] for d in g["rows"]) for g in b["groups"])
        last = b["groups"][-1]["rows"][-1]["row"]
        out.append(f"{i:>2}  {b['first_row']:>3}-{last:<3}  {xyz[0][1]:>5} {xyz[1][1]:>4} {xyz[2][1]:>5}   {cols}")
        coords.append({"block": i, "rows": [b["first_row"], last],
                       "x": xyz[0][1], "y": xyz[1][1], "z": xyz[2][1],
                       "groups": [{"bar": g["bar"], "cols": [d["col"] for d in g["rows"]]} for g in b["groups"]]})

    out.append("\nReading check: which column is zero?")
    for name, key in (("A..J = 1..9,0 (number row)", NUMBER_ROW), ("A..J = 0..9", ZERO_FIRST)):
        nums = [number(g, key)[0].lstrip("-") for b in blocks for g in b["groups"]]
        lead0 = [n for n in nums if len(n) > 1 and n[0] == "0"]
        ys = [number(b["groups"][1], key)[1] for b in blocks]
        out.append(f"  {name:28s} numbers with a leading zero: {len(lead0):2d} {lead0}   Y values: {ys}")

    out.append("\nHidden rows 108-115 (merged A109:J115), not part of this puzzle per OP:")
    out.append(hidden_text)
    out.append("\nVigenere, key CANISMAJOR, letters only (digits and punctuation pass through):")
    out.append(vigenere_decrypt(hidden_text, "CANISMAJOR"))

    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    with open(os.path.join(ROOT, "results", "decode.txt"), "w") as f:
        f.write("\n".join(out) + "\n")
    with open(os.path.join(ROOT, "transcription.txt"), "w") as f:
        f.write("Rows 1-107 of Sheet1, columns A-J.  # black  - grey  o white bar  (blank = unstyled)\n")
        f.write("Bars are merged rows (A:J); their colour is the colour of the merged cell.\n\n")
        for r, line in lines:
            f.write(f"{r:3d} |{line}|\n")
        f.write("\nHidden rows 108-115, merged A109:J115, text in A109:\n\n" + hidden_text + "\n")
    with open(os.path.join(ROOT, "transcription.json"), "w") as f:
        json.dump({"source": "https://docs.google.com/spreadsheets/d/1WxkMFalJRoml2OlbzdGxNHsCXlf3zpMpuxzqjyP4Ubk/",
                   "legend": {"#": "black", "-": "grey D9D9D9", "o": "white", " ": "unstyled"},
                   "rows": {str(r): line for r, line in lines},
                   "blocks": coords,
                   "hidden_rows_text": hidden_text,
                   "hidden_rows_plain": vigenere_decrypt(hidden_text, "CANISMAJOR")},
                  f, indent=1)
    print("\n".join(out))


if __name__ == "__main__":
    main()
