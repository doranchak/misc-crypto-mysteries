"""Compare my number transcription (decoded with 1=H) with the OP's letter grid (image 3)."""
import os
from common import load_grid, num2let, SRC, RES

g = load_grid()
op = [l.split() for l in open(os.path.join(SRC, "op_letter_grid.txt")) if l.strip() and not l.startswith("#")]
diff = []
for r in range(18):
    for c in range(16):
        mine = num2let(g[r][c])
        if mine != op[r][c]:
            diff.append("row %d col %d: number %s -> %s here, OP has %s" % (r + 1, c + 1, g[r][c], mine, op[r][c]))
out = ["Cells compared: 288; differences: %d" % len(diff)] + diff
open(os.path.join(RES, "compare_op_grid.txt"), "w").write("\n".join(out) + "\n")
print("\n".join(out))
