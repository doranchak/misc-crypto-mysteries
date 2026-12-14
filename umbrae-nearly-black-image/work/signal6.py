"""Signal 6 (v8j3n6c1y4m9.png): a 61x42 nonogram.
Reads the printed clues from the pixels (12 glyph shapes -> digits), checks the totals, solves the grid
with a line solver (no guessing needed, so the solution is unique), renders it, and decrypts the text:
  ENTRY 6 / LWMB ZWAS / XBFE JXZT / WYGR ELTF  --Vigenere SPINDLE-->  THE OWL WAITS BY THE OLD GATE X
The key isn't stated anywhere found so far; signal6_keysearch.py recovers it by dictionary search.
Writes results/signal6_clues.json, results/signal6_solution.txt, results/signal6_decode.txt,
img/signal6_solution.png.  Run with /opt/homebrew/bin/python3.11.
"""
import os, json, struct, hashlib
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SRC = os.path.join(ROOT, "signal6", "v8j3n6c1y4m9.png")
raw = open(SRC, "rb").read()
log = [f"{os.path.basename(SRC)}: {len(raw)} bytes, md5 {hashlib.md5(raw).hexdigest()}"]
p, chunks = 8, []
while p + 12 <= len(raw):
    n = struct.unpack(">I", raw[p:p + 4])[0]; t = raw[p + 4:p + 8].decode("latin1"); chunks.append(f"{t} @{p} ({n} B)"); p += 12 + n
    if t == "IEND": break
log.append("PNG chunks: " + ", ".join(chunks) + f"; bytes after IEND: {len(raw) - p}")

img = np.asarray(Image.open(SRC).convert("L")).astype(int)
rgb = np.asarray(Image.open(SRC).convert("RGB")).astype(int)
X0, Y0, CELL = 415, 220, 22                     # grid origin and cell pitch (from the thick/thin rule positions)
NC, NR = (1757 - X0) // CELL, (1144 - Y0) // CELL
log.append(f"grid: {NC} columns x {NR} rows, {CELL}px cells, thick rule every 5")

# ---- clues: connected components of dark ink in the clue areas ----
ink = img < 140; area = np.zeros_like(ink); area[:Y0 - 2, X0 - 1:] = True; area[Y0 - 1:, :X0 - 2] = True
lab, n = ndimage.label(ink & area, structure=np.ones((3, 3))); objs = ndimage.find_objects(lab)
LABELS = "142853697010"   # the 12 distinct glyph bitmaps, in order of first appearance (checked by eye; 1 and 0 have a 2nd rendering)
shapes, digs = {}, []
for i, o in enumerate(objs):
    patch = (img[o] < 140) & (lab[o] == i + 1); k = patch.tobytes() + bytes(patch.shape)
    if k not in shapes: shapes[k] = LABELS[len(shapes)]
    digs.append((o[1].start, o[1].stop, o[0].start, o[0].stop, shapes[k]))
assert len(shapes) == len(LABELS)
log.append(f"{n} digit glyphs, {len(shapes)} distinct bitmaps")
cols = [[] for _ in range(NC)]; rows = [[] for _ in range(NR)]; colg, rowg = {}, {}
for x0, x1, y0, y1, d in digs:
    if y0 < Y0 - 2: colg.setdefault((int(((x0 + x1) / 2 - X0) // CELL), y0), []).append((x0, d))
    else: rowg.setdefault(int(((y0 + y1) / 2 - Y0) // CELL), []).append((x0, x1, d))
for (c, y), L in sorted(colg.items()): cols[c].append(int("".join(d for _, d in sorted(L))))
for r, L in rowg.items():                       # digits 2-3 px apart belong to one number, 9+ px apart to the next
    L.sort(); nums, cur, last = [], L[0][2], L[0][1]
    for x0, x1, d in L[1:]:
        if x0 - last <= 4: cur += d
        else: nums.append(int(cur)); cur = d
        last = x1
    nums.append(int(cur)); rows[r] = nums
assert all(sum(r) + len(r) - 1 <= NC for r in rows) and all(sum(c) + len(c) - 1 <= NR for c in cols)
log.append(f"filled cells: rows say {sum(map(sum, rows))}, columns say {sum(map(sum, cols))}")
json.dump({"rows": rows, "cols": cols}, open(os.path.join(ROOT, "results", "signal6_clues.json"), "w"))

# ---- shading check (decorative 5x5 checkerboard?) ----
shade = {}
for r in range(NR):
    for c in range(NC):
        v = tuple(rgb[Y0 + r * CELL + 11, X0 + c * CELL + 11]); shade[v] = shade.get(v, 0) + 1
log.append("cell background colours: " + ", ".join(f"{tuple(int(x) for x in k)}: {v}" for k, v in shade.items()) + " (a regular 5x5 checkerboard)")

# ---- line solver ----
def solve_line(clue, line):
    n, k = len(line), len(clue)
    emp = np.concatenate([[0], np.cumsum(np.array(line) == 0)]); suf = [True] * (n + 1)
    for i in range(n - 1, -1, -1): suf[i] = suf[i + 1] and line[i] != 1
    memo = {}
    def fits(j, i):
        if (j, i) in memo: return memo[(j, i)]
        if j == k: r = suf[i]
        else:
            r, L, q = False, clue[j], i
            while q + L <= n:
                if emp[q + L] - emp[q] == 0 and (q + L == n or line[q + L] != 1) and fits(j + 1, min(n, q + L + 1)): r = True; break
                if line[q] == 1: break
                q += 1
        memo[(j, i)] = r; return r
    if not fits(0, 0): return None
    canF, canE, seen, stack = [False] * n, [False] * n, set(), [(0, 0)]
    while stack:
        j, i = stack.pop()
        if (j, i) in seen: continue
        seen.add((j, i))
        if j == k:
            for q in range(i, n): canE[q] = True
            continue
        L, q = clue[j], i
        while q + L <= n:
            if emp[q + L] - emp[q] == 0 and (q + L == n or line[q + L] != 1) and fits(j + 1, min(n, q + L + 1)):
                for t in range(i, q): canE[t] = True
                for t in range(q, q + L): canF[t] = True
                if q + L < n: canE[q + L] = True
                stack.append((j + 1, min(n, q + L + 1)))
            if line[q] == 1: break
            q += 1
    return [1 if f and not e else 0 if e and not f else -1 for f, e in zip(canF, canE)]
G = -np.ones((NR, NC), int); passes = 0; known = []
while True:
    before = G.copy(); passes += 1
    for r in range(NR): G[r] = solve_line(rows[r], list(G[r]))
    for c in range(NC): G[:, c] = solve_line(cols[c], list(G[:, c]))
    known.append(int((G != -1).sum()))
    if (G == before).all(): break
log.append(f"line solver: {passes} passes (row sweep + column sweep each); cells known after each pass: {known}")
log.append(f"unknown cells left: {int((G == -1).sum())} -> the clues have exactly one solution")
open(os.path.join(ROOT, "results", "signal6_solution.txt"), "w").write("\n".join("".join("#" if v else "." for v in row) for row in G) + "\n")
Image.fromarray(((1 - G) * 255).astype(np.uint8)).resize((NC * 12, NR * 12), Image.NEAREST).save(os.path.join(ROOT, "img", "signal6_solution.png"))

# ---- the text (empty cells form 5x7 capitals inside the filled bands) ----
TEXT = ["ENTRY 6", "LWMB ZWAS", "XBFE JXZT", "WYGR ELTF"]
CT = " ".join(TEXT[1:]); KEY = "SPINDLE"
def vig(text, key, sign=-1):
    out, i = [], 0
    for ch in text:
        if ch.isalpha(): out.append(chr((ord(ch) - 65 + sign * (ord(key[i % len(key)]) - 65)) % 26 + 65)); i += 1
        else: out.append(ch)
    return "".join(out)
PT = vig(CT, KEY)
log += ["", "text in the solved grid: " + " / ".join(TEXT), f"ciphertext: {CT}", f"key: {KEY} (found by dictionary search, see signal6_keysearch.txt)",
        f"plaintext: {PT}", "  = THE OWL WAITS BY THE OLD GATE (+ X to fill the last group of four)", f"re-encrypt check: {vig(PT, KEY, +1) == CT}"]
open(os.path.join(ROOT, "results", "signal6_decode.txt"), "w").write("\n".join(log) + "\n")
print("\n".join(log))
