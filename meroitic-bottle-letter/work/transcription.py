# -*- coding: utf-8 -*-
"""Glyph-level transcription of the four-page bottle letter.

Each line is written in VISUAL order (left to right, as the signs sit on the
paper), lines top to bottom.  One look-alike character stands for one sign:

  92 = a      9 = e      ɜ = e (the m-sign "3" used for e)   4 = i
  ⱡ  = i (4 with a double bar)   Ⅲ = y     Ⅶ = s     V = u/v   ∠ = v
  VV = w      ʟʟ = w (variant)   x / X = n (slanted / upright cross)
  ẋ  = g (cross with a dot)      D = d     ȥ = l     ᑭ = b
  Ʒ  = k (long-tailed form)      ʒ = c (short form)    3 = m     ш = o
  ṡ  = t (S with a dot)          ⊟ = h     ⊖ = r     Ⴛ = f     Ƶ = p
  ፲፩ = Ethiopic numeral 11      𓐂𓎆 = Egyptian numeral 19 (nine strokes, ∩)
  ▒  = sign hidden by glare on the lamination
  . , ; ! " - / → are written as they appear; spaces are the writer's gaps.

Reading order: start at the BOTTOM line of a page, read each line RIGHT to
LEFT, move UP a line; pages run 1 (moja) -> 2 (mbili) -> 3 (tatu) -> 4 (nne).
"""

PAGES = {
    1: [
        "9ẋD9ȥVVш xƷ x4",
        "D9V4ȥ 4 Ʒʒ92ȥᑭ",
        "ẋx43шʒ9ᑭ Ʒx4Ⅶ",
        ".Ⅲx4ṡⅦ9D XVVш Ⅲ3",
        "⊖9ṡⅦ923 9xш ȥ92 4 ṡ",
        "VVшxƷ шD 4 ṡVᑭ",
        ",⊟ṡ 92 9D Ⴛш 934ṡ",
        "Ⅲ3 ṡшxVVшxƷ 4",
        "ẋx⊟ṡшX 9293 шṡ",
        "Ⅶ4⊟ṡ 9ṡ⊖ʟʟ xD4D 4",
    ],
    2: [
        ".Ⅲ92D Ⅲx92 4Dx92ʒ4",
        "Dx92. ȥ92X⊖9ṡ9 Ⅶ4",
        "929D Dx92 ṡ⊖ш⊟Ⅶ",
        "Ⅶ4 Ⴛ4ȥ ṡVᑭ .ⅦⅢ92D",
        "ṡx94 ʒx92 9⊟ṡ x4",
        "9⊖9VV 9VV 9Ʒ4ȥ Ƶшṡ",
        "9⊟ṡ ṡ92 9ȥƵш9Ƶ",
        "Ʒ⊟ʒ92ȥᑭ 99Ⅶ шṡ",
        "ṡⅦ⊖4⊟ṡ 4 .93 ⊖шႻ",
        "⊖92Ƶ9⊖Ƶ Dшẋ",
        "Dx92 ⅦⅦ9DDшẋ ṡ92⊟ṡ",
        "9ẋD9ȥVVш xƷ",
        "⊖шႻ ⊖9ẋxV⊟ 4",
        ".Ⅲȥ Ƶш9Ƶ Ⅲ3",
        "Ⴛш Ⅲ⊖шṡ4Ⴛ 9⊟ṡ",
        "⊖шႻ 9∠4ȥ 4",
    ],
    3: [
        ".Ⅶ3929⊖D",
        "ႻшDx92ȥ ṡ92Vṡ",
        "ɜ⊟ṡ шṡ ȥVшⅦ Ⅲ3 Ⅶ",
        "9392⊖Ⴛ ȥ92ʒ4Ⅶ4Ⴛ",
        "D9Ⅶ92ɜʒɜD Ⅲ3 ⊖ш",
        "ⅢDшᑭ x492ȥ Ⅶ",
        "Ⅲ3 Ⅶ 992 Ⴛш",
        "Ⅶ⊖92Ⅲ ፲፩ шṡ 𓐂𓎆 Ⴛш",
        "9ẋ92 9⊟ṡ x99VVṡ9ᑭ",
        "Ⅲȥ⊖929 94D4 Ⴛ4\"",
        ";Ⅶ4 ⊟ṡ 4Ⅶ92ᑭX",
        "92ᑭ92ᑭ/923923 ƷⅦ92 ⱡ Ⅶ",
        "xш4Ⅶ4xx43 Ⅲ3 ⊟Ⅶⱡxx4 Ⴛ 4",
        "9⊖шႻ9ᑭ ⊖ш4▒4ṡ Ⅲ3",
        "9⊖шႻ9ᑭ 94D ṡ⊟ẋ43 4",
    ],
    4: [
        "!9ʒ992Ƶ-Ⅶṡx9ʒ9D Ⅲ3 ⊟ẋV⊖⊟ṡ",
        "x⊖шᑭ9⊖ 93 9ȥ шṡ Ⅶ4",
        "x4VVшṡ ⊖4⊖⊖шVV ⊖VшⅢ",
        "⊖шႻ Xш4ṡVȥшⅦ",
        "ȥ929⊖92⊟ṡ ṡVᑭ",
        "......Dȥ⊟ʒ ⊖VшⅢ",
        "Xш4ṡ92x Ʒʒ92ȥᑭ 9⊟ṡ",
        "шṡ ȥVшⅦ Ⅲ3 x9Ⅶ",
        "....9Ⅶ929ȥƵ x9⊟ṡ",
        "D9D99x ⊖9ȥ шx 34",
        "ƷX⊟ṡ VшⅢ Dx92",
        "92 9ȥƵш9Ƶ Ⅲ3",
        "ẋx4D4ẋ ɜẋx92 9⊟ṡ 9ᑭ",
        "DȥVшVV 4 .9ʒ92ƵⅦ",
        "Dx92 934ṡ .ⅦⅢX4ṡⅦɜD",
        "Ⴛш Dшẋ 9⊟ṡ",
        "92xшVVƷ 9ᑭ 93 ṡ9ȥ",
    ],
}

# Ink note on page 1 (two short lines left of the cartouche), same system.
PEN_NOTE = ["ṡ92Vṡ 92⊟ṡ шṡ", "3⊖Ⴛ →"]

# Multi-character signs first (greedy tokeniser).
TOKENS = ["92", "VV", "ʟʟ", "፲፩", "𓐂𓎆"]

KEY = {
    "92": "a", "9": "e", "ɜ": "e", "4": "i", "ⱡ": "i", "Ⅲ": "y", "Ⅶ": "s",
    "V": "u", "∠": "v", "VV": "w", "ʟʟ": "w", "x": "n", "X": "n", "ẋ": "g",
    "D": "d", "ȥ": "l", "ᑭ": "b", "Ʒ": "k", "ʒ": "c", "3": "m", "ш": "o",
    "ṡ": "t", "⊟": "h", "⊖": "r", "Ⴛ": "f", "Ƶ": "p",
    "፲፩": "11", "𓐂𓎆": "19", "▒": "?",
    ".": ".", ",": ",", ";": ";", "!": "!", "\"": "\"", "-": "-", "/": "/",
    "→": "→", " ": " ",
}


def tokenize(s):
    out, i = [], 0
    while i < len(s):
        for t in TOKENS:
            if s.startswith(t, i):
                out.append(t)
                i += len(t)
                break
        else:
            out.append(s[i])
            i += 1
    return out


def read_line(s):
    """Literal letters of one line in reading order (right to left)."""
    return "".join(KEY[t] for t in reversed(tokenize(s)))


def read_page(lines):
    """Literal text of a page: bottom line first."""
    return [read_line(s) for s in reversed(lines)]


if __name__ == "__main__":
    for p, lines in PAGES.items():
        print(f"--- page {p} ---")
        for s in read_page(lines):
            print("  " + s)
    print("--- pen note ---")
    for s in PEN_NOTE:
        print("  " + read_line(s))
