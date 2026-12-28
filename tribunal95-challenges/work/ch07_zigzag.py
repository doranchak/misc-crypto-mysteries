"""Challenge 7: the 81-character QR text as a 9x9 grid.

Run: /opt/homebrew/bin/python3.11 -I work/ch07_zigzag.py
The X's fill both diagonals and cut the grid into four triangles (top, right, bottom, left).
Turn each triangle so its long side is at the top, then read it along the lines parallel to its
right-hand edge (down-left diagonals), starting at the right.  Each triangle gives 16 characters:
7 content characters followed by "CLUE n:a,b".  Number the triangles 1-4 by n (top, left, bottom,
right: counter-clockwise).  Stack the four 7-character pieces as rows of a 4x7 matrix in that order
and read it in a zigzag over its anti-diagonals (as in JPEG), starting at the top-left: the clues
(1,1) (2,1) (1,2) (1,3) are the first four cells of that zigzag."""
Q3 = 'X1,:EC/RXEX11LLFX3R-XU.:X1,CCPX:XU4:EL7/XMBLE:2UXUXT9C,2XA4UXL/1XTPL31XTXHOCE:,2X'   # current image
Q1 = 'X1.:EC/RXEX11LLFX3R-XU.:X1,CCPX:XU4:EL4/XMBLE:2UXUXT9C,2XA7UXL/1XTPL31XTXHOCE:,2X'   # first version
def rot(p, k):                      # rotate a 9x9 position k quarter-turns clockwise
    r, c = p
    for _ in range(k): r, c = c, 8 - r
    return r, c
def triangle_text(g, k):
    """triangle that sits k quarter-turns clockwise of the top one, read in its own frame"""
    out = ''
    for start in range(7, 0, -1):                 # top-row cell (0,start), then down-left
        r, c = 0, start
        while r < c and r + c <= 7:
            rr, cc = rot((r, c), k); out += g[rr][cc]; r += 1; c -= 1
    return out
def solve(q):
    g = [q[i:i + 9] for i in range(0, 81, 9)]
    tri = {k: triangle_text(g, k) for k in range(4)}   # 0 top, 1 right, 2 bottom, 3 left
    pieces = {}
    for k, s in tri.items():
        content, clue = s[:7], s[7:]
        pieces[int(clue[4])] = (content, clue, k)
    M = [pieces[n][0] for n in (1, 2, 3, 4)]
    zig = ''
    for d in range(4 + 7 - 1):                      # anti-diagonal d: cells (r, d - r)
        cells = [(r, d - r) for r in range(4) if 0 <= d - r < 7]
        if d % 2 == 1: cells = cells[::-1]          # even diagonals run down, odd ones up
        zig += ''.join(M[r][c] for r, c in cells)
    return tri, pieces, M, zig
if __name__ == '__main__':
    for name, q in (('current', Q3), ('first version', Q1)):
        tri, pieces, M, zig = solve(q)
        print(name)
        for n in (1, 2, 3, 4): print('  piece', n, pieces[n][0], pieces[n][1], 'triangle', 'TRBL'[pieces[n][2]])
        print('  zigzag:', zig)
