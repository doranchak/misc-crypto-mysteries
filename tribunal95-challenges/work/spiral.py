def spiral_order(R, C, start='tl', cw=True):
    # returns list of (r,c) visiting grid in spiral from a corner inward
    seen = set(); out = []
    corners = {'tl': (0, 0), 'tr': (0, C-1), 'br': (R-1, C-1), 'bl': (R-1, 0)}
    r, c = corners[start]
    # direction sequences
    dirs_cw = [(0, 1), (1, 0), (0, -1), (-1, 0)]   # right, down, left, up
    if cw:
        first = {'tl': 0, 'tr': 1, 'br': 2, 'bl': 3}[start]
        dirs = dirs_cw
    else:
        dirs = [(1, 0), (0, 1), (-1, 0), (0, -1)]   # down, right, up, left
        first = {'tl': 0, 'bl': 1, 'br': 2, 'tr': 3}[start]
    d = first
    for _ in range(R*C):
        out.append((r, c)); seen.add((r, c))
        for t in range(4):
            dr, dc = dirs[(d+t) % 4]
            nr, nc = r+dr, c+dc
            if 0 <= nr < R and 0 <= nc < C and (nr, nc) not in seen:
                d = (d+t) % 4; r, c = nr, nc; break
    return out
