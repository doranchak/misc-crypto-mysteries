"""Decode u/anon00f's "Games - Cipher puzzle" (r/codes 1qx0nwf).

Each highlighted Carcassonne tile is one letter. Read the tiles as they lie
(no rotating), left to right, top to bottom. For every tile edge note whether
it is FIELD (green) or NOT field (road or city -- both count the same).
The four yes/no answers (N, E, S, W) give a 4-bit code; a meeple on the tile
selects a different letter for the same code.

Usage: python3.11 decode.py            -> decodes the puzzle and the OP's hint image
"""
import json
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent

# Key recovered from the known plaintext (code = N E S W, 1 = road/city, 0 = field).
KEY = {
    "0001": "T", "0011": "P", "0101": "E", "0110": "M", "0111": "S",
    "1001": "G", "1010": "R", "1011": "A", "1100": "Y", "1101": "I",
    "1110": "H", "1111": "W",
    "0110+blue": "L", "0101+red": "N",
}

def classify_strip(px):
    R, G, B = px[..., 0], px[..., 1], px[..., 2]
    road = (R > 185) & (G > 185) & (B > 170) & (np.abs(R - G) < 30)
    green = (G > R + 15) & (G > B + 40)
    city = ~road & ~green
    return road.mean(), city.mean(), green.mean()

def edge_letters(T):
    """Return 'NESW' string of F/R/C for one tile crop (numpy HxWx3)."""
    n = T.shape[0]
    d = max(4, n // 28); m = max(2, n // 85)
    lo, hi = int(n * 0.35), int(n * 0.65)
    strips = {"N": T[m:m+d, lo:hi], "E": T[lo:hi, n-m-d:n-m].transpose(1, 0, 2),
              "S": T[n-m-d:n-m, lo:hi], "W": T[lo:hi, m:m+d].transpose(1, 0, 2)}
    sig = ""
    for k in "NESW":
        r, c, g = classify_strip(strips[k])
        sig += "R" if r > 0.12 else ("C" if c > 0.5 else "F")
    return sig

def meeple(T):
    R, G, B = T[..., 0], T[..., 1], T[..., 2]
    blue = ((B > 120) & (B > R + 60) & (B > G + 30)).sum()
    red = ((R > 150) & (G < 90) & (B < 90)).sum()
    if blue > 400: return "blue"
    if red > 400: return "red"
    return ""

def decode_grid(img_path, xs, ys, min_bright=80):
    a = np.asarray(Image.open(img_path).convert("RGB")).astype(int)
    tiles = []
    for r in range(len(ys) - 1):
        for c in range(len(xs) - 1):
            x0, x1, y0, y1 = xs[c], xs[c+1], ys[r], ys[r+1]
            T = a[y0:y1, x0:x1]
            if T[10:-10, 10:-10].mean() < min_bright:   # darkened background = not part of the message
                continue
            e = edge_letters(T)
            code = "".join("0" if ch == "F" else "1" for ch in e)
            mp = meeple(T)
            k = code + ("+" + mp if mp else "")
            tiles.append(dict(i=len(tiles) + 1, r=r, c=c, box=[x0, y0, x1, y1], edges=e,
                              code=code, meeple=mp, letter=KEY.get(k, "?")))
    return tiles

if __name__ == "__main__":
    XS = [83, 254, 424, 595, 766, 937, 1108, 1279, 1451, 1622, 1793]
    YS = [70, 241, 412, 583, 754, 925, 1096]
    puzzle = decode_grid(ROOT / "img/games-cipher-puzzle.png", XS, YS)
    pt = "".join(t["letter"] for t in puzzle)
    print(len(puzzle), "tiles ->", pt)
    hint = decode_grid(ROOT / "img/op-hint-imgur-zytouRL.jpg", [310, 636, 961, 1286, 1612], [295, 620])
    print("OP hint image ->", "".join(t["letter"] for t in hint), [t["edges"] + "/" + t["meeple"] for t in hint])
    expected = "THESEARETHEGAMESWEPLAYWEARETHENAMESTHEYSAY"
    print("matches lyric:", pt == expected)
    (ROOT / "results/tiles.json").write_text(json.dumps(puzzle, indent=1))
    (ROOT / "results/hint_tiles.json").write_text(json.dumps(hint, indent=1))
    (ROOT / "results/results.json").write_text(json.dumps(dict(
        plaintext=pt, spaced="THESE ARE THE GAMES WE PLAY, WE ARE THE NAMES THEY SAY",
        hint_image=("".join(t["letter"] for t in hint)), key=KEY,
        distinct=len(set(pt)), length=len(pt), e_count=pt.count("E")), indent=1))
