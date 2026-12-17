"""Decode the grid with n -> letter (1=H) and read the lower-left triangle
diagonal by diagonal. Writes results/decoded_grid.txt and results/poem.txt."""
import os
from common import load_grid, num2let, lower_diagonals, upper_cells, RES, NR, NC

g = load_grid()
out = []
out.append("Decoded grid (1=H, 2=I, ... 19=Z, 20=A, ... 26=G); '_' = empty cell\n")
for r in range(NR):
    out.append(" ".join(num2let(v) for v in g[r]))
out.append("")
out.append("Lower-left triangle marked (upper-right shown in lower case):")
for r in range(NR):
    out.append(" ".join(num2let(g[r][c]) if c <= r else num2let(g[r][c]).lower() for c in range(NC)))

text = "".join(num2let(g[r][c]) for r, c in lower_diagonals())
out.append("")
out.append("Lower triangle read diagonal by diagonal (%d cells):" % len(text))
out.append(text)

POEM = ["WRITTEN BY A STRANGER", "YOU DONT KNOW MY NAME", "NO MEANING IN THE STAMPS MARK",
        "MY SUMMERS DROWN IN RAIN", "IM THANKFUL IM NOT BOUND HERE", "MY SOUL WAS MADE TO ROAM",
        "AND MAYBE WE WILL MEET THERE IN OUR ETERNAL HOME"]
flat = "".join(l.replace(" ", "") for l in POEM)
assert text.startswith(flat), (text[:len(flat)], flat)
out.append("Matches the poem for the first %d letters; left over: %s" % (len(flat), text[len(flat):]))
pos = 0
diags = lower_diagonals()
out.append("")
for line in POEM:
    n = len(line.replace(" ", ""))
    cells = diags[pos:pos + n]
    out.append("%-50s cells %s .. %s" % (line, "r%dc%d" % (cells[0][0] + 1, cells[0][1] + 1),
                                          "r%dc%d" % (cells[-1][0] + 1, cells[-1][1] + 1)))
    pos += n
rest = diags[pos:]
out.append("left-over cells: " + ", ".join("r%dc%d=%d(%s)" % (r + 1, c + 1, g[r][c], num2let(g[r][c])) for r, c in rest))

ut = "".join(num2let(g[r][c]) for r, c in upper_cells())
out.append("")
out.append("Upper-right triangle, row by row (%d cells): %s" % (len(ut), ut))

open(os.path.join(RES, "decoded_grid.txt"), "w").write("\n".join(out) + "\n")
open(os.path.join(RES, "poem.txt"), "w").write("\n".join(POEM) + "\n" + "left over: " + text[len(flat):] + "\n")
print("\n".join(out))
