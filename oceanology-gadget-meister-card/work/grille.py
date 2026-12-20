"""The 'Uncle Gepetto' Cardan grille from Spyology (Templar 2008), as seen laid on the
card in Patrick's Attic's video (LbQCC2XgTis, ~18:37): 16 windows on the 7x14 grid.
Reads the message, checks the alternatives that the grille rules out, and counts how
many ways the plaintext could be embedded in the grid without the grille."""
import sys, json
sys.path.insert(0, '.')
from grid import ROWS, FLAT

# (row, first col, last col) for every window, in reading order
WINDOWS = [(0, 0, 1), (0, 12, 13),
           (1, 0, 3), (1, 7, 10),
           (2, 0, 1), (2, 5, 6), (2, 12, 13),
           (3, 8, 11),
           (4, 1, 5), (4, 10, 13),
           (5, 0, 2), (5, 5, 7), (5, 9, 10),
           (6, 1, 3), (6, 7, 8), (6, 12, 13)]
MASK = [[0] * 14 for _ in range(7)]
for r, a, b in WINDOWS:
    for c in range(a, b + 1):
        MASK[r][c] = 1

def read(rows, mask=MASK):
    return "".join(rows[r][c] for r in range(7) for c in range(14) if mask[r][c])

if __name__ == "__main__":
    out = {}
    pt = read(ROWS)
    print("windows:", len(WINDOWS), "cells:", sum(map(sum, MASK)), "of 98")
    print("revealed:", pt)
    print("pieces:", " | ".join("".join(ROWS[r][a:b + 1]) for r, a, b in WINDOWS))
    for r in range(7):
        print("  ", " ".join(ROWS[r][c] if MASK[r][c] else "·" for c in range(14)))
    out["revealed"] = pt
    out["pieces"] = ["".join(ROWS[r][a:b + 1]) for r, a, b in WINDOWS]
    filler = "".join(ROWS[r][c] for r in range(7) for c in range(14) if not MASK[r][c])
    print("filler (52):", filler)
    out["filler"] = filler
    # compare with the dagmartimler.com recreation (results/grille_mask.json, if present)
    try:
        rec = json.load(open("../results/grille_mask.json"))["mask"]
        diff = [(r, c, ROWS[r][c]) for r in range(7) for c in range(14) if rec[r][c] != MASK[r][c]]
        print("recreation differs at:", diff)
        out["recreation_diff"] = diff
    except FileNotFoundError:
        pass
    # shifted grille positions read nothing sensible
    for dr, dc in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
        s = "".join(ROWS[r + dr][c + dc] for r in range(7) for c in range(14)
                    if MASK[r][c] and 0 <= r + dr < 7 and 0 <= c + dc < 14)
        print(f"grille shifted ({dr:+d},{dc:+d}):", s)
    # number of ways to embed the plaintext as a subsequence of the 98 cells (no grille)
    def count(text, s=FLAT):
        dp = [1] + [0] * len(text)
        for ch in s:
            for j in range(len(text), 0, -1):
                if text[j - 1] == ch:
                    dp[j] += dp[j - 1]
        return dp[len(text)]
    n = count(pt)
    print("subsequence embeddings of the 46-char plaintext in the grid:", n)
    out["embeddings"] = n
    # alternatives a solver without the grille has to choose between
    alts = {"MEET (M E ... E T)": "MEET", "ME AT (M E . . A ... T)": "MEAT",
            "time 1430": "1430", "time 4:15 (415)": "415", "date 15 OCT": "15OCT", "date OCT 22": "OCT22",
            "DEC (D E ... C)": "DEC"}
    for k, v in alts.items():
        print(f"  {k:28s} possible as subsequence: {count(v) > 0}  ({count(v)} ways)")
    json.dump(out, open("../results/grille_reading.json", "w"), indent=1)
